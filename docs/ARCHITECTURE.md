# Architecture

## Shape of the project

`mac-vitals` is deliberately small:

- one Python package
- one sampler that reads local host state
- one OTLP/console exporter runtime
- one CLI with two modes

There is no local database, no web UI, and no local Prometheus dependency.

## Why OTLP HTTP

The current Orchid observability cluster already exposes the collector at:

```text
https://otel.orchid-labs.xyz
```

That collector accepts OTLP HTTP on `/v1/metrics`, so the Mac can push outbound
without exposing a scrape endpoint back to the cluster.

That is a better fit for a laptop than:

- scraping Prometheus remotely across changing networks
- exposing a local exporter on the Mac
- keeping a heavyweight agent stack around all the time

## Runtime model

The process is meant to run under `launchd` every time the user session is up.

Flow:

1. create metric instruments
2. sample host vitals on callback
3. export on a fixed interval
4. sleep between intervals

The `sample` command exists so you can inspect data locally without exporting it.

## Tradeoffs

### Chosen

- simple implementation
- low moving parts
- easy local debug
- easy future Grafana dashboarding

### Deferred

- temperature/fan sensors
- per-process metrics
- Wi-Fi SSID quality
- deep battery health stats
- a first-class Grafana dashboard repo integration

