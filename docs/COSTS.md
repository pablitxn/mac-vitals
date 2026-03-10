# Costs

This repo is intentionally aimed at the low-overhead end of the spectrum.

## Expected cost

For this implementation, the expected steady-state footprint should be in the
"small Python process" range, not "full agent stack" range.

Rough expectation:

- RAM: tens of MB, not hundreds
- CPU: near idle except during sampling/export ticks
- battery: low but non-zero if left running permanently

## Why this approach

Compared with a full local collector stack, this project avoids:

- extra scrape services
- extra local dashboards
- extra daemons beyond one small exporter process

Compared with a one-shot shell script, this project still gives:

- proper OTLP export
- structured metric names
- direct Grafana/Prometheus integration path

## If this still feels too heavy

The next step down would be replacing OTLP export with:

- local JSON snapshots
- or a simple shell script + file log

That would be cheaper, but then it would stop being a real metrics pipeline.

