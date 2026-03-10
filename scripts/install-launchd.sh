#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="/Users/pablitxn/repos/mac-vitals"
PLIST_NAME="com.pablitxn.mac-vitals.plist"
TARGET_DIR="${HOME}/Library/LaunchAgents"

mkdir -p "${TARGET_DIR}"
cp "${REPO_DIR}/launchd/${PLIST_NAME}" "${TARGET_DIR}/${PLIST_NAME}"
launchctl unload "${TARGET_DIR}/${PLIST_NAME}" 2>/dev/null || true
launchctl load "${TARGET_DIR}/${PLIST_NAME}"
launchctl start "com.pablitxn.mac-vitals"

echo "launchd service installed: ${TARGET_DIR}/${PLIST_NAME}"

