# launchd

The repo ships a ready-to-edit plist in:

```text
launchd/com.pablitxn.mac-vitals.plist
```

## Install

```bash
cd /Users/pablitxn/repos/mac-vitals
uv sync
mkdir -p ~/Library/LaunchAgents
cp launchd/com.pablitxn.mac-vitals.plist ~/Library/LaunchAgents/
launchctl unload ~/Library/LaunchAgents/com.pablitxn.mac-vitals.plist 2>/dev/null || true
launchctl load ~/Library/LaunchAgents/com.pablitxn.mac-vitals.plist
launchctl start com.pablitxn.mac-vitals
```

## Logs

The plist writes to:

- `/Users/pablitxn/Library/Logs/mac-vitals.stdout.log`
- `/Users/pablitxn/Library/Logs/mac-vitals.stderr.log`

## Stop

```bash
launchctl stop com.pablitxn.mac-vitals
launchctl unload ~/Library/LaunchAgents/com.pablitxn.mac-vitals.plist
```

## Edit points

- OTLP endpoint
- interval
- host alias
- service name

