from __future__ import annotations

from dataclasses import dataclass
from os import environ


DEFAULT_OTLP_ENDPOINT = "https://otel.orchid-labs.xyz/v1/metrics"


@dataclass(slots=True)
class Config:
    exporter: str = "console"
    interval_seconds: int = 60
    max_iterations: int | None = None
    otlp_endpoint: str = DEFAULT_OTLP_ENDPOINT
    otlp_timeout_seconds: float = 10.0
    service_name: str = "mac-vitals"
    deployment_environment: str = "local-mac"
    host_alias: str | None = None

    @classmethod
    def from_env(cls) -> "Config":
        max_iterations_raw = environ.get("MAC_VITALS_MAX_ITERATIONS")
        return cls(
            exporter=environ.get("MAC_VITALS_EXPORTER", "console"),
            interval_seconds=int(environ.get("MAC_VITALS_INTERVAL_SECONDS", "60")),
            max_iterations=int(max_iterations_raw) if max_iterations_raw else None,
            otlp_endpoint=environ.get("MAC_VITALS_OTLP_ENDPOINT", DEFAULT_OTLP_ENDPOINT),
            otlp_timeout_seconds=float(
                environ.get("MAC_VITALS_OTLP_TIMEOUT_SECONDS", "10")
            ),
            service_name=environ.get("MAC_VITALS_SERVICE_NAME", "mac-vitals"),
            deployment_environment=environ.get(
                "MAC_VITALS_DEPLOYMENT_ENVIRONMENT", "local-mac"
            ),
            host_alias=environ.get("MAC_VITALS_HOST_ALIAS") or None,
        )

