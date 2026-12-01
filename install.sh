#!/usr/bin/env bash
set -euo pipefail

APP_NAME="stash"
LIB_DIR="/usr/local/lib/${APP_NAME}"
VENV_DIR="${LIB_DIR}/.venv"
BIN_LINK="/usr/local/bin/${APP_NAME}"
ETC_DIR="/etc/${APP_NAME}"

FAST_MODE=false

# Parse flags
for arg in "$@"; do
    case "$arg" in
        -f|--fast)
            FAST_MODE=true
            ;;
        -h|--help)
            echo "Usage: sudo ./install.sh [-f|--fast]"
            echo "  -f, --fast   Skip venv creation, pip upgrades, and dependency checks (code-only update)"
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            echo "Usage: sudo ./install.sh [-f|--fast]" >&2
            exit 1
            ;;
    esac
done

# Ensure root privileges for /usr/local and /etc writes
if [[ $EUID -ne 0 ]]; then
    echo "Error: Run with sudo (e.g., sudo ./install.sh)" >&2
    exit 1
fi

# Resolve the real user behind sudo for XDG config initialization
TARGET_USER="${SUDO_USER:-$USER}"
TARGET_HOME=$(getent passwd "$TARGET_USER" | cut -d: -f6)
XDG_CONFIG_DIR="${TARGET_HOME}/.config/${APP_NAME}"

if [[ "$FAST_MODE" == true && -d "$VENV_DIR" ]]; then
    echo "==> Fast mode: updating ${APP_NAME} package files only..."
    "${VENV_DIR}/bin/python" -c "import setuptools" 2>/dev/null || "${VENV_DIR}/bin/pip" install --no-cache-dir setuptools >/dev/null
    "${VENV_DIR}/bin/pip" install --no-deps --no-build-isolation --no-cache-dir . >/dev/null
    echo "==> Done (fast update)."
    exit 0
elif [[ "$FAST_MODE" == true ]]; then
    echo "==> Fast mode requested, but no existing venv found. Running full install..."
fi

echo "==> Creating installation directories..."
install -d -m 0755 "$LIB_DIR" "$ETC_DIR"

echo "==> Building isolated virtual environment at ${VENV_DIR}..."
python3 -m venv "$VENV_DIR"
"${VENV_DIR}/bin/pip" install --upgrade pip setuptools wheel >/dev/null
"${VENV_DIR}/bin/pip" install --no-cache-dir .

echo "==> Linking executable to ${BIN_LINK}..."
ln -sf "${VENV_DIR}/bin/${APP_NAME}" "$BIN_LINK"

echo "==> Deploying default configuration to ${ETC_DIR}..."
if [[ -d "config" ]]; then
    for cfg in config/*; do
        [[ -e "$cfg" ]] || continue
        dest="${ETC_DIR}/$(basename "$cfg")"
        if [[ ! -f "$dest" ]]; then
            install -m 0644 "$cfg" "$dest"
            echo "    Installed ${dest}"
        else
            install -m 0644 "$cfg" "${dest}.default"
            echo "    Preserved existing ${dest} (wrote ${dest}.default)"
        fi
    done
fi

# Seed user XDG config directory if running under sudo for a non-root user
if [[ -n "${SUDO_USER:-}" && -f "${ETC_DIR}/config.toml" ]]; then
    echo "==> Initializing XDG user config at ${XDG_CONFIG_DIR}..."
    sudo -u "$TARGET_USER" install -d -m 0700 "$XDG_CONFIG_DIR"
    if [[ ! -f "${XDG_CONFIG_DIR}/config.toml" ]]; then
        sudo -u "$TARGET_USER" install -m 0600 "${ETC_DIR}/config.toml" "${XDG_CONFIG_DIR}/config.toml"
        echo "    Seeded ${XDG_CONFIG_DIR}/config.toml"
    else
        echo "    Existing user config preserved at ${XDG_CONFIG_DIR}/config.toml"
    fi
fi

echo "==> Done. Run '${APP_NAME} --help' to verify."
