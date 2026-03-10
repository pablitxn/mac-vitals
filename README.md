# mac-vitals

Tiny macOS host vitals collector for Orchid observability.

`mac-vitals` is intentionally small:

- it samples a few useful host metrics from this Mac
- it can print them locally as JSON
- it can export them over OTLP HTTP to `otel.orchid-labs.xyz`
- it is designed to run from `launchd` with low operational friction

The first goal is not "enterprise endpoint monitoring." The first goal is:

1. keep the process simple enough to trust
2. keep memory/CPU overhead low
3. make the data show up in Grafana without inventing a huge platform around one laptop

## What it collects

- CPU utilization and load averages
- memory used/available/utilization
- swap used
- root filesystem used/free/utilization
- uptime
- battery level/charging/time remaining when available
- network I/O counters by interface

The full metric list lives in [docs/METRICS.md](docs/METRICS.md).

## Quickstart

```bash
cd /Users/pablitxn/repos/mac-vitals
uv sync
uv run mac-vitals sample
uv run mac-vitals run --exporter console --interval 10 --max-iterations 1
```

To export into the Orchid observability cluster:

```bash
cd /Users/pablitxn/repos/mac-vitals
uv run mac-vitals run --exporter otlp-http --interval 60
```

Default OTLP endpoint:

```text
https://otel.orchid-labs.xyz/v1/metrics
```

## Modes

- `sample`: one-shot JSON snapshot for local inspection
- `run`: periodic exporter loop

## Docs

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/SETUP.md](docs/SETUP.md)
- [docs/METRICS.md](docs/METRICS.md)
- [docs/LAUNCHD.md](docs/LAUNCHD.md)
- [docs/COSTS.md](docs/COSTS.md)

