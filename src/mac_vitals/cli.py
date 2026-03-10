from __future__ import annotations

import argparse
import json
import sys
import time

from .config import Config
from .sampler import SnapshotSampler
from .telemetry import MetricsRuntime


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mac-vitals",
        description="Tiny macOS host vitals collector for Orchid observability.",
    )
    parser.add_argument(
        "--host-alias",
        help="Override the detected host name for exported metrics.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    sample = subparsers.add_parser("sample", help="Print one-shot JSON snapshot.")
    sample.set_defaults(handler=handle_sample)

    run = subparsers.add_parser("run", help="Run the periodic metrics exporter.")
    run.add_argument(
        "--exporter",
        choices=("console", "otlp-http"),
        help="Exporter backend. Defaults to MAC_VITALS_EXPORTER or console.",
    )
    run.add_argument(
        "--interval",
        type=int,
        help="Export interval in seconds. Defaults to MAC_VITALS_INTERVAL_SECONDS or 60.",
    )
    run.add_argument(
        "--max-iterations",
        type=int,
        help="Exit after N export intervals. Useful for smoke tests.",
    )
    run.add_argument(
        "--otlp-endpoint",
        help="Full OTLP HTTP metrics endpoint, e.g. https://otel.orchid-labs.xyz/v1/metrics",
    )
    run.set_defaults(handler=handle_run)

    return parser


def handle_sample(args: argparse.Namespace) -> int:
    sampler = SnapshotSampler(host_alias=args.host_alias)
    snapshot = sampler.sample()
    print(json.dumps(snapshot.to_dict(), indent=2, sort_keys=True))
    return 0


def handle_run(args: argparse.Namespace) -> int:
    config = Config.from_env()
    if args.exporter:
        config.exporter = args.exporter
    if args.interval:
        config.interval_seconds = args.interval
    if args.max_iterations:
        config.max_iterations = args.max_iterations
    if args.otlp_endpoint:
        config.otlp_endpoint = args.otlp_endpoint
    if args.host_alias:
        config.host_alias = args.host_alias

    runtime = MetricsRuntime(config)
    print(
        json.dumps(
            {
                "event": "mac-vitals-started",
                "exporter": config.exporter,
                "interval_seconds": config.interval_seconds,
                "otlp_endpoint": config.otlp_endpoint if config.exporter == "otlp-http" else None,
                "host_alias": config.host_alias,
                "max_iterations": config.max_iterations,
            },
            sort_keys=True,
        )
    )

    iterations = 0
    try:
        while True:
            sleep_seconds = max(config.interval_seconds + 1, 2)
            time.sleep(sleep_seconds)
            runtime.force_flush()
            iterations += 1
            if config.max_iterations is not None and iterations >= config.max_iterations:
                break
    except KeyboardInterrupt:
        return 130
    finally:
        runtime.shutdown()

    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.handler(args))


if __name__ == "__main__":
    sys.exit(main())

