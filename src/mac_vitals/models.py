from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass(slots=True)
class BatterySnapshot:
    present: bool
    level_ratio: float | None
    is_charging: bool | None
    time_remaining_seconds: float | None
    source: str


@dataclass(slots=True)
class NetworkInterfaceSnapshot:
    name: str
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    errin: int
    errout: int
    dropin: int
    dropout: int


@dataclass(slots=True)
class SystemSnapshot:
    captured_at: str
    host_name: str
    cpu_utilization_ratio: float
    load_1m: float
    load_5m: float
    load_15m: float
    memory_used_bytes: int
    memory_available_bytes: int
    memory_utilization_ratio: float
    swap_used_bytes: int
    disk_root_used_bytes: int
    disk_root_free_bytes: int
    disk_root_utilization_ratio: float
    uptime_seconds: float
    battery: BatterySnapshot
    network_interfaces: list[NetworkInterfaceSnapshot]

    @classmethod
    def captured_now(
        cls,
        *,
        host_name: str,
        cpu_utilization_ratio: float,
        load_1m: float,
        load_5m: float,
        load_15m: float,
        memory_used_bytes: int,
        memory_available_bytes: int,
        memory_utilization_ratio: float,
        swap_used_bytes: int,
        disk_root_used_bytes: int,
        disk_root_free_bytes: int,
        disk_root_utilization_ratio: float,
        uptime_seconds: float,
        battery: BatterySnapshot,
        network_interfaces: list[NetworkInterfaceSnapshot],
    ) -> "SystemSnapshot":
        return cls(
            captured_at=datetime.now(timezone.utc).isoformat(),
            host_name=host_name,
            cpu_utilization_ratio=cpu_utilization_ratio,
            load_1m=load_1m,
            load_5m=load_5m,
            load_15m=load_15m,
            memory_used_bytes=memory_used_bytes,
            memory_available_bytes=memory_available_bytes,
            memory_utilization_ratio=memory_utilization_ratio,
            swap_used_bytes=swap_used_bytes,
            disk_root_used_bytes=disk_root_used_bytes,
            disk_root_free_bytes=disk_root_free_bytes,
            disk_root_utilization_ratio=disk_root_utilization_ratio,
            uptime_seconds=uptime_seconds,
            battery=battery,
            network_interfaces=network_interfaces,
        )

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

