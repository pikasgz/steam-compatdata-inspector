#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -eq 0 ]]; then
    printf '%s\n' "Do not run this installer as root. Install it as your desktop user." >&2
    exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
INSTALL_DIR="$DATA_HOME/steam-compatdata-inspector"
BIN_DIR="$HOME/.local/bin"
LAUNCHER="$BIN_DIR/steam-compatdata-inspector"

command -v python3 >/dev/null 2>&1 || {
    printf '%s\n' "python3 is required." >&2
    exit 1
}
python3 -m venv --help >/dev/null 2>&1 || {
    printf '%s\n' "The Python venv module is required (install python3-venv)." >&2
    exit 1
}

mkdir -p "$INSTALL_DIR" "$BIN_DIR"
install -m 0644 "$SCRIPT_DIR/steam-compatdata-inspector.py" "$INSTALL_DIR/steam-compatdata-inspector.py"
install -m 0644 "$SCRIPT_DIR/requirements.txt" "$INSTALL_DIR/requirements.txt"
python3 -m venv "$INSTALL_DIR/venv"
"$INSTALL_DIR/venv/bin/python" -m pip install --disable-pip-version-check -r "$INSTALL_DIR/requirements.txt"

cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash
exec "$INSTALL_DIR/venv/bin/python" "$INSTALL_DIR/steam-compatdata-inspector.py" "\$@"
EOF
chmod 0755 "$LAUNCHER"

printf 'Installed: %s\n' "$LAUNCHER"
printf '%s\n' "Run: steam-compatdata-inspector"
printf '%s\n' "Ensure $BIN_DIR is in your PATH."
