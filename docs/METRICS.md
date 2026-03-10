# Metrics

## Gauges

- `mac_vitals_up`
- `mac_vitals_cpu_utilization_ratio`
- `mac_vitals_load_average{period="1m|5m|15m"}`
- `mac_vitals_memory_used_bytes`
- `mac_vitals_memory_available_bytes`
- `mac_vitals_memory_utilization_ratio`
- `mac_vitals_swap_used_bytes`
- `mac_vitals_disk_bytes{mountpoint="/",state="used|free"}`
- `mac_vitals_disk_utilization_ratio{mountpoint="/"}`
- `mac_vitals_uptime_seconds`
- `mac_vitals_battery_level_ratio`
- `mac_vitals_battery_charging`
- `mac_vitals_battery_time_remaining_seconds`

## Counters

- `mac_vitals_network_io_bytes_total{interface,direction}`
- `mac_vitals_network_packets_total{interface,direction}`
- `mac_vitals_network_errors_total{interface,direction}`

## Resource attributes

- `service.name=mac-vitals`
- `deployment.environment=local-mac`
- `host.name=<detected host name>`
- `host.arch=<machine arch>`
- `os.type=darwin`

## Notes

- Network metrics are cumulative host counters.
- Battery metrics are omitted when the battery state cannot be detected.
- Some interfaces are intentionally filtered out to reduce useless noise:
  `lo0`, `awdl0`, `bridge0`, `utun*`, `vmenet*`, and similar ephemeral interfaces.

