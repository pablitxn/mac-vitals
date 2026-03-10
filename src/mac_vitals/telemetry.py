from __future__ import annotations

import platform
import time
from dataclasses import dataclass

from opentelemetry import metrics
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.metrics import Observation
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader,
)
from opentelemetry.sdk.resources import Resource

from .config import Config
from .sampler import SnapshotSampler


@dataclass(slots=True)
class SnapshotCache:
    sampler: SnapshotSampler
    ttl_seconds: float = 1.0
    _captured_at: float = 0.0
    _snapshot: object | None = None

    def get(self):
        now = time.monotonic()
        if self._snapshot is None or (now - self._captured_at) > self.ttl_seconds:
            self._snapshot = self.sampler.sample()
            self._captured_at = now
        return self._snapshot


class MetricsRuntime:
    def __init__(self, config: Config):
        self.config = config
        self.sampler = SnapshotSampler(host_alias=config.host_alias)
        self.cache = SnapshotCache(self.sampler)
        self.provider = MeterProvider(
            resource=self._build_resource(),
            metric_readers=[self._build_reader()],
        )
        metrics.set_meter_provider(self.provider)
        self.meter = self.provider.get_meter("mac-vitals", version="0.1.0")
        self._register_instruments()

    def _build_resource(self) -> Resource:
        host_name = self.sampler.sample().host_name
        return Resource.create(
            {
                "service.name": self.config.service_name,
                "service.version": "0.1.0",
                "deployment.environment": self.config.deployment_environment,
                "host.name": host_name,
                "host.arch": platform.machine(),
                "os.type": platform.system().lower(),
            }
        )

    def _build_reader(self) -> PeriodicExportingMetricReader:
        if self.config.exporter == "console":
            exporter = ConsoleMetricExporter()
        elif self.config.exporter == "otlp-http":
            exporter = OTLPMetricExporter(
                endpoint=self.config.otlp_endpoint,
                timeout=self.config.otlp_timeout_seconds,
            )
        else:
            raise ValueError(f"Unsupported exporter: {self.config.exporter}")

        return PeriodicExportingMetricReader(
            exporter,
            export_interval_millis=self.config.interval_seconds * 1000,
        )

    def _register_instruments(self) -> None:
        self.meter.create_observable_gauge(
            "mac_vitals_up",
            callbacks=[lambda options: [Observation(1)]],
            unit="1",
            description="Always-on heartbeat gauge for the mac-vitals process.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_cpu_utilization_ratio",
            callbacks=[self._cpu_utilization_callback],
            unit="1",
            description="Total CPU utilization ratio.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_load_average",
            callbacks=[self._load_average_callback],
            unit="1",
            description="System load average by period.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_memory_used_bytes",
            callbacks=[lambda options: [Observation(self.cache.get().memory_used_bytes)]],
            unit="By",
            description="Used memory in bytes.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_memory_available_bytes",
            callbacks=[
                lambda options: [Observation(self.cache.get().memory_available_bytes)]
            ],
            unit="By",
            description="Available memory in bytes.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_memory_utilization_ratio",
            callbacks=[
                lambda options: [Observation(self.cache.get().memory_utilization_ratio)]
            ],
            unit="1",
            description="Memory utilization ratio.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_swap_used_bytes",
            callbacks=[lambda options: [Observation(self.cache.get().swap_used_bytes)]],
            unit="By",
            description="Used swap in bytes.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_disk_bytes",
            callbacks=[self._disk_callback],
            unit="By",
            description="Root filesystem free and used bytes.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_disk_utilization_ratio",
            callbacks=[
                lambda options: [
                    Observation(
                        self.cache.get().disk_root_utilization_ratio,
                        {"mountpoint": "/"},
                    )
                ]
            ],
            unit="1",
            description="Root filesystem utilization ratio.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_uptime_seconds",
            callbacks=[lambda options: [Observation(self.cache.get().uptime_seconds)]],
            unit="s",
            description="Host uptime in seconds.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_battery_level_ratio",
            callbacks=[self._battery_level_callback],
            unit="1",
            description="Battery charge ratio.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_battery_charging",
            callbacks=[self._battery_charging_callback],
            unit="1",
            description="Battery charging state as 1 or 0.",
        )
        self.meter.create_observable_gauge(
            "mac_vitals_battery_time_remaining_seconds",
            callbacks=[self._battery_time_remaining_callback],
            unit="s",
            description="Battery time remaining in seconds when available.",
        )
        self.meter.create_observable_counter(
            "mac_vitals_network_io_bytes_total",
            callbacks=[self._network_bytes_callback],
            unit="By",
            description="Network I/O cumulative byte counters by interface and direction.",
        )
        self.meter.create_observable_counter(
            "mac_vitals_network_packets_total",
            callbacks=[self._network_packets_callback],
            unit="1",
            description="Network packet counters by interface and direction.",
        )
        self.meter.create_observable_counter(
            "mac_vitals_network_errors_total",
            callbacks=[self._network_errors_callback],
            unit="1",
            description="Network error counters by interface and direction.",
        )

    def _cpu_utilization_callback(self, options):
        snapshot = self.cache.get()
        return [Observation(snapshot.cpu_utilization_ratio, {"cpu": "total"})]

    def _load_average_callback(self, options):
        snapshot = self.cache.get()
        return [
            Observation(snapshot.load_1m, {"period": "1m"}),
            Observation(snapshot.load_5m, {"period": "5m"}),
            Observation(snapshot.load_15m, {"period": "15m"}),
        ]

    def _disk_callback(self, options):
        snapshot = self.cache.get()
        return [
            Observation(snapshot.disk_root_used_bytes, {"mountpoint": "/", "state": "used"}),
            Observation(snapshot.disk_root_free_bytes, {"mountpoint": "/", "state": "free"}),
        ]

    def _battery_level_callback(self, options):
        snapshot = self.cache.get()
        battery = snapshot.battery
        if battery.level_ratio is None:
            return []
        return [Observation(battery.level_ratio)]

    def _battery_charging_callback(self, options):
        snapshot = self.cache.get()
        battery = snapshot.battery
        if battery.is_charging is None:
            return []
        return [Observation(1 if battery.is_charging else 0)]

    def _battery_time_remaining_callback(self, options):
        snapshot = self.cache.get()
        battery = snapshot.battery
        if battery.time_remaining_seconds is None:
            return []
        return [Observation(battery.time_remaining_seconds)]

    def _network_bytes_callback(self, options):
        snapshot = self.cache.get()
        observations: list[Observation] = []
        for interface in snapshot.network_interfaces:
            observations.append(
                Observation(
                    interface.bytes_sent,
                    {"interface": interface.name, "direction": "transmit"},
                )
            )
            observations.append(
                Observation(
                    interface.bytes_recv,
                    {"interface": interface.name, "direction": "receive"},
                )
            )
        return observations

    def _network_packets_callback(self, options):
        snapshot = self.cache.get()
        observations: list[Observation] = []
        for interface in snapshot.network_interfaces:
            observations.append(
                Observation(
                    interface.packets_sent,
                    {"interface": interface.name, "direction": "transmit"},
                )
            )
            observations.append(
                Observation(
                    interface.packets_recv,
                    {"interface": interface.name, "direction": "receive"},
                )
            )
        return observations

    def _network_errors_callback(self, options):
        snapshot = self.cache.get()
        observations: list[Observation] = []
        for interface in snapshot.network_interfaces:
            observations.append(
                Observation(
                    interface.errout,
                    {"interface": interface.name, "direction": "transmit"},
                )
            )
            observations.append(
                Observation(
                    interface.errin,
                    {"interface": interface.name, "direction": "receive"},
                )
            )
        return observations

    def force_flush(self) -> None:
        self.provider.force_flush()

    def shutdown(self) -> None:
        self.provider.shutdown()

