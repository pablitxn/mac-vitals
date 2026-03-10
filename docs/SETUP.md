# Setup

## Local setup

```bash
cd /Users/pablitxn/repos/mac-vitals
uv sync
uv run mac-vitals sample
```

## Console smoke test

```bash
cd /Users/pablitxn/repos/mac-vitals
uv run mac-vitals run --exporter console --interval 10 --max-iterations 1
```

## OTLP export smoke test

```bash
cd /Users/pablitxn/repos/mac-vitals
uv run mac-vitals run --exporter otlp-http --interval 10 --max-iterations 1
```

Default endpoint:

```text
https://otel.orchid-labs.xyz/v1/metrics
```

## Environment variables

- `MAC_VITALS_EXPORTER`
- `MAC_VITALS_INTERVAL_SECONDS`
- `MAC_VITALS_MAX_ITERATIONS`
- `MAC_VITALS_OTLP_ENDPOINT`
- `MAC_VITALS_OTLP_TIMEOUT_SECONDS`
- `MAC_VITALS_SERVICE_NAME`
- `MAC_VITALS_DEPLOYMENT_ENVIRONMENT`
- `MAC_VITALS_HOST_ALIAS`

Example:

```bash
export MAC_VITALS_EXPORTER=otlp-http
export MAC_VITALS_INTERVAL_SECONDS=60
export MAC_VITALS_OTLP_ENDPOINT=https://otel.orchid-labs.xyz/v1/metrics
export MAC_VITALS_SERVICE_NAME=mac-vitals
export MAC_VITALS_DEPLOYMENT_ENVIRONMENT=local-mac
```

## Expected network path

- Mac pushes OTLP HTTP to `otel.orchid-labs.xyz`
- cluster collector receives metrics
- collector re-exposes them to Prometheus
- Grafana reads them from Prometheus

## Failure modes to expect

- laptop asleep: no data
- network change/WireGuard down: export failures until connectivity returns
- collector auth/policy changes: OTLP export breaks even if local sampling still works

