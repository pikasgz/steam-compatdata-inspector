#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    printf '%s\n' "Do not run this uninstaller as root. Run it as the installing desktop user." >&2
    exit 1
fi

DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
INSTALL_DIR="$DATA_HOME/steam-compatdata-inspector"
LAUNCHER="$HOME/.local/bin/steam-compatdata-inspector"

rm -rf -- "$INSTALL_DIR"
rm -f -- "$LAUNCHER"

printf '%s\n' "Steam Compatdata Inspector has been uninstalled."
