from __future__ import annotations

import re
import socket
import subprocess
import time
from dataclasses import dataclass

import psutil

from .models import BatterySnapshot, NetworkInterfaceSnapshot, SystemSnapshot


IGNORED_INTERFACES = {
    "ap1",
    "ap2",
    "awdl0",
    "bridge0",
    "gif0",
    "llw0",
    "lo0",
    "stf0",
}


def _run(command: list[str]) -> str:
    completed = subprocess.run(
        command,
        capture_output=True,
        check=False,
        text=True,
    )
    if completed.returncode != 0:
        return ""
    return completed.stdout.strip()


def detect_host_name(host_alias: str | None = None) -> str:
    if host_alias:
        return host_alias

    for command in (
        ["scutil", "--get", "ComputerName"],
        ["scutil", "--get", "LocalHostName"],
    ):
        value = _run(command)
        if value:
            return value

    return socket.gethostname()


def parse_battery_snapshot() -> BatterySnapshot:
    battery = psutil.sensors_battery()
    if battery is not None:
        seconds = None if battery.secsleft in (-1, -2) else float(battery.secsleft)
        return BatterySnapshot(
            present=True,
            level_ratio=round(float(battery.percent) / 100.0, 4),
            is_charging=bool(battery.power_plugged),
            time_remaining_seconds=seconds,
            source="psutil",
        )

    raw = _run(["pmset", "-g", "batt"])
    if not raw:
        return BatterySnapshot(
            present=False,
            level_ratio=None,
            is_charging=None,
            time_remaining_seconds=None,
            source="pmset",
        )

    percent_match = re.search(r"(\d+)%", raw)
    state_match = re.search(r";\s*([a-zA-Z ]+?);", raw)
    time_match = re.search(r";\s*(\d+):(\d+)\s+remaining", raw)

    level_ratio = None
    if percent_match:
        level_ratio = round(int(percent_match.group(1)) / 100.0, 4)

    is_charging = None
    if state_match:
        state = state_match.group(1).strip().lower()
        is_charging = state in {"charging", "charged", "finishing charge"}

    time_remaining_seconds = None
    if time_match:
        hours = int(time_match.group(1))
        minutes = int(time_match.group(2))
        time_remaining_seconds = float(hours * 3600 + minutes * 60)

    return BatterySnapshot(
        present=True,
        level_ratio=level_ratio,
        is_charging=is_charging,
        time_remaining_seconds=time_remaining_seconds,
        source="pmset",
    )


def collect_network_interfaces() -> list[NetworkInterfaceSnapshot]:
    counters = psutil.net_io_counters(pernic=True)
    items: list[NetworkInterfaceSnapshot] = []

    for name in sorted(counters):
        if name in IGNORED_INTERFACES:
            continue
        if name.startswith(("utun", "vmenet")):
            continue

        stats = counters[name]
        if not any(
            (
                stats.bytes_sent,
                stats.bytes_recv,
                stats.packets_sent,
                stats.packets_recv,
                stats.errin,
                stats.errout,
                stats.dropin,
                stats.dropout,
            )
        ):
            continue
        items.append(
            NetworkInterfaceSnapshot(
                name=name,
                bytes_sent=int(stats.bytes_sent),
                bytes_recv=int(stats.bytes_recv),
                packets_sent=int(stats.packets_sent),
                packets_recv=int(stats.packets_recv),
                errin=int(stats.errin),
                errout=int(stats.errout),
                dropin=int(stats.dropin),
                dropout=int(stats.dropout),
            )
        )

    return items


@dataclass(slots=True)
class SnapshotSampler:
    host_alias: str | None = None

    def __post_init__(self) -> None:
        # Prime psutil's rolling CPU sampler to avoid a misleading initial 0.0.
        psutil.cpu_percent(interval=None)

    def sample(self) -> SystemSnapshot:
        virtual = psutil.virtual_memory()
        swap = psutil.swap_memory()
        disk = psutil.disk_usage("/")
        cpu_ratio = round(psutil.cpu_percent(interval=0.1) / 100.0, 4)
        load_1m, load_5m, load_15m = os_loadavg()

        return SystemSnapshot.captured_now(
            host_name=detect_host_name(self.host_alias),
            cpu_utilization_ratio=cpu_ratio,
            load_1m=load_1m,
            load_5m=load_5m,
            load_15m=load_15m,
            memory_used_bytes=int(virtual.used),
            memory_available_bytes=int(virtual.available),
            memory_utilization_ratio=round(float(virtual.percent) / 100.0, 4),
            swap_used_bytes=int(swap.used),
            disk_root_used_bytes=int(disk.used),
            disk_root_free_bytes=int(disk.free),
            disk_root_utilization_ratio=round(float(disk.percent) / 100.0, 4),
            uptime_seconds=round(time.time() - psutil.boot_time(), 3),
            battery=parse_battery_snapshot(),
            network_interfaces=collect_network_interfaces(),
        )


def os_loadavg() -> tuple[float, float, float]:
    try:
        one, five, fifteen = psutil.getloadavg()
    except (AttributeError, OSError):
        return 0.0, 0.0, 0.0
    return round(one, 4), round(five, 4), round(fifteen, 4)
