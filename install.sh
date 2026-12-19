#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIST_DIR="$ROOT_DIR/dist"
LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"

THEME_ID="Plasma2000"
LNF_ID="org.plasma2000.desktop"
START_APPLET_ID="org.plasma2000.startmenu"

DO_APPLY=false
DO_APPLY_LAYOUT=false
DO_RESTART_SHELL=false
DO_FIREFOX=false
DO_DISCORD=false
DO_NATIVE_FRAMES=false
NATIVE_FRAME_APPS="discord,spotify,slack"
DO_SYSTEM=false
DO_UNINSTALL=false
SKIP_BUILD=false

usage() {
    cat <<EOF
Usage: ./install.sh [options]

Options:
  --apply                  Install and apply Plasma2000 colors, Plasma style, icons, Aurorae,
                           Start menu, Quick Launch, Alt+Tab switcher, Splash Screen, Sound Theme,
                           launch hourglass, Kvantum, GTK 3/4, and Win2000 Slate Blue wallpaper
  --apply-layout           Same as --apply, plus applies the classic docked Win2000 taskbar layout
  --restart-shell          Restart plasmashell after applying so cached panel widgets/icons reload
  --firefox                Also install Firefox userChrome.css into detected Firefox profile(s)
  --discord                Also install Plasma2000 Classic & Slate Night themes into detected
                           Vesktop / Vencord / Equibop / BetterDiscord directories
  --native-frames[=APPS]   Add KWin Window Rules forcing native Plasma2000 frames on frameless
                           Electron/CEF apps (default: discord,spotify,slack)
  --system                 Install system-wide SDDM login theme & Plymouth boot splash (requires sudo)
  --skip-build             Install from existing dist/ without re-running scripts/build.py
  --uninstall              Remove all locally installed Plasma2000 (and legacy Plasma98) files
  -h, --help               Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --apply)
            DO_APPLY=true
            shift
            ;;
        --apply-layout)
            DO_APPLY=true
            DO_APPLY_LAYOUT=true
            shift
            ;;
        --restart-shell)
            DO_RESTART_SHELL=true
            shift
            ;;
        --firefox)
            DO_FIREFOX=true
            shift
            ;;
        --discord)
            DO_DISCORD=true
            shift
            ;;
        --native-frames)
            DO_NATIVE_FRAMES=true
            shift
            ;;
        --native-frames=*)
            DO_NATIVE_FRAMES=true
            NATIVE_FRAME_APPS="${1#*=}"
            if [[ -z "$NATIVE_FRAME_APPS" ]]; then
                echo "Error: --native-frames= requires a comma-separated list of app classes (e.g. discord,steam)." >&2
                exit 1
            fi
            shift
            ;;
        --system)
            DO_SYSTEM=true
            shift
            ;;
        --skip-build)
            SKIP_BUILD=true
            shift
            ;;
        --uninstall)
            DO_UNINSTALL=true
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            usage
            exit 1
            ;;
    esac
done

cleanup_legacy_plasma98() {
    rm -f  "$LOCAL_SHARE/color-schemes/Plasma98.colors"
    rm -rf "$LOCAL_SHARE/aurorae/themes/Plasma98"
    rm -rf "$LOCAL_SHARE/icons/Plasma98"
    rm -rf "$LOCAL_SHARE/icons/Plasma98-Cursors"
    rm -rf "$HOME/.icons/Plasma98-Cursors"
    rm -rf "$LOCAL_SHARE/plasma/desktoptheme/Plasma98"
    rm -rf "$LOCAL_SHARE/plasma/look-and-feel/org.plasma98.desktop"
    rm -rf "$LOCAL_SHARE/themes/Plasma98"
    rm -rf "$HOME/.themes/Plasma98"
    rm -f  "$LOCAL_SHARE/konsole/Plasma98-DOS.colorscheme"
    rm -f  "$LOCAL_SHARE/konsole/Plasma98-Light.colorscheme"
    rm -rf "$LOCAL_SHARE/wallpapers/Plasma98-Teal"
    rm -rf "$LOCAL_SHARE/wallpapers/Plasma98-TealGrid"
    rm -rf "$LOCAL_SHARE/wallpapers/Plasma98-Clouds"
    rm -rf "$LOCAL_SHARE/wallpapers/Plasma98-Tiles"
    rm -rf "$CONFIG_HOME/Kvantum/Plasma98"
    rm -f  "$CONFIG_HOME/ghostty/themes/Plasma98-DOS"
    rm -f  "$CONFIG_HOME/ghostty/themes/Plasma98-Light"
    rm -f  "$CONFIG_HOME/ghostty/plasma98.conf"
    rm -f  "$CONFIG_HOME/alacritty/themes/Plasma98-DOS.toml"
    rm -f  "$CONFIG_HOME/alacritty/themes/Plasma98-Light.toml"
    rm -rf "$HOME/.antigravity-ide/extensions/plasma98-theme"
    rm -rf "$HOME/.vscode/extensions/plasma98-theme"
    rm -rf "$HOME/.vscode-oss/extensions/plasma98-theme"
}

manage_kwin_native_frames() {
    local mode="$1"
    local apps_csv="${2:-}"
    local rules_file="$CONFIG_HOME/kwinrulesrc"

    local kwin_ver=""
    if command -v kwin_wayland >/dev/null 2>&1; then
        kwin_ver="$(kwin_wayland --version 2>/dev/null | awk '{print $2}' || true)"
    elif command -v kwin_x11 >/dev/null 2>&1; then
        kwin_ver="$(kwin_x11 --version 2>/dev/null | awk '{print $2}' || true)"
    fi

    python3 - "$rules_file" "$mode" "$apps_csv" "$kwin_ver" <<'PY'
import re
import sys
import uuid
from pathlib import Path

rules_path = Path(sys.argv[1])
mode = sys.argv[2]
apps_csv = sys.argv[3]
kwin_ver = sys.argv[4]

def parse_ini(text: str):
    sections: list[tuple[str | None, list[str]]] = []
    cur_hdr: str | None = None
    cur_lines: list[str] = []
    for raw in text.splitlines():
        m = re.match(r"^\[([^\]]+)\]\s*$", raw)
        if m:
            sections.append((cur_hdr, cur_lines))
            cur_hdr = m.group(1)
            cur_lines = []
        else:
            cur_lines.append(raw)
    sections.append((cur_hdr, cur_lines))
    return sections

def get_kv(lines: list[str], key: str) -> str | None:
    prefix = f"{key}="
    for ln in lines:
        if ln.startswith(prefix):
            return ln[len(prefix):]
    return None

def is_modern_kwin(ver: str, general_lines: list[str]) -> bool:
    if get_kv(general_lines, "Order") is not None:
        return True
    if get_kv(general_lines, "rules") is not None or get_kv(general_lines, "count") is not None:
        return False
    m = re.match(r"^(\d+)\.(\d+)", ver.strip())
    if m:
        major, minor = int(m.group(1)), int(m.group(2))
        return (major, minor) >= (6, 6)
    return True

def is_managed_section(hdr: str | None, lines: list[str]) -> bool:
    if not hdr or hdr == "General":
        return False
    desc = get_kv(lines, "Description") or ""
    return desc.startswith("Plasma2000: ") and desc.endswith(" Native Frame")

if not rules_path.exists():
    if mode == "remove":
        sys.exit(0)
    raw_text = ""
else:
    raw_text = rules_path.read_text(encoding="utf-8")

sections = parse_ini(raw_text)
general_lines: list[str] = []
other_sections: list[tuple[str | None, list[str]]] = []
removed_ids: set[str] = set()

for hdr, lines in sections:
    if hdr == "General":
        general_lines = lines
    elif is_managed_section(hdr, lines):
        assert hdr is not None
        removed_ids.add(hdr)
    else:
        other_sections.append((hdr, lines))

modern = is_modern_kwin(kwin_ver, general_lines)

existing_order_raw = get_kv(general_lines, "Order") if modern else get_kv(general_lines, "rules")
if existing_order_raw is None:
    existing_order_raw = get_kv(general_lines, "Order") or get_kv(general_lines, "rules") or ""

order_ids = [x.strip() for x in existing_order_raw.split(",") if x.strip() and x.strip() not in removed_ids]

added_apps: list[str] = []
new_rule_sections: list[tuple[str, list[str]]] = []

if mode == "apply":
    seen: set[str] = set()
    for raw_app in apps_csv.split(","):
        app = raw_app.strip()
        if not app:
            continue
        key = app.lower()
        if key in seen:
            continue
        seen.add(key)
        rule_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"plasma2000.kwin.native-frame.{key}"))
        label = app[0].upper() + app[1:] if app.islower() else app
        rule_lines = [
            f"Description=Plasma2000: {label} Native Frame",
        ]
        if modern:
            rule_lines.extend([
                "decorationpolicy=server",
                "decorationpolicyrule=2",
            ])
        else:
            rule_lines.extend([
                "noborder=false",
                "noborderrule=2",
            ])
        rule_lines.extend([
            "types=1",
            f"wmclass={app}",
            "wmclasscomplete=false",
            "wmclassmatch=1",
            "",
        ])
        new_rule_sections.append((rule_id, rule_lines))
        if rule_id not in order_ids:
            order_ids.append(rule_id)
        added_apps.append(app)

# Rebuild [General] preserving any unrelated keys
clean_general = [
    ln for ln in general_lines
    if ln.strip() and not ln.startswith(("Order=", "rules=", "count="))
]
if order_ids:
    if modern:
        clean_general.append(f"Order={','.join(order_ids)}")
    else:
        clean_general.append(f"count={len(order_ids)}")
        clean_general.append(f"rules={','.join(order_ids)}")

out_blocks: list[str] = []
for hdr, lines in other_sections:
    trimmed = "\n".join(lines).strip()
    if hdr is None:
        if trimmed:
            out_blocks.append(trimmed)
    else:
        out_blocks.append(f"[{hdr}]\n{trimmed}" if trimmed else f"[{hdr}]")

for hdr, lines in new_rule_sections:
    trimmed = "\n".join(lines).strip()
    out_blocks.append(f"[{hdr}]\n{trimmed}")

if clean_general:
    out_blocks.append("[General]\n" + "\n".join(clean_general))

if not out_blocks and mode == "remove":
    if rules_path.exists():
        rules_path.unlink()
    if removed_ids:
        print(f"  [ok] Removed {len(removed_ids)} Plasma2000 KWin native-frame rule(s)")
    sys.exit(0)

rules_path.parent.mkdir(parents=True, exist_ok=True)
rules_path.write_text("\n\n".join(out_blocks).rstrip("\n") + "\n", encoding="utf-8")

if mode == "apply":
    print(f"  [ok] Configured KWin native-frame rules for: {', '.join(added_apps)}")
elif removed_ids:
    print(f"  [ok] Removed {len(removed_ids)} Plasma2000 KWin native-frame rule(s)")
PY

    if command -v qdbus6 >/dev/null 2>&1; then
        qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    elif command -v qdbus >/dev/null 2>&1; then
        qdbus org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    fi
}

if [[ "$DO_UNINSTALL" == true ]]; then
    echo "Removing Plasma2000 (and legacy Plasma98) from $LOCAL_SHARE and $CONFIG_HOME ..."
    bash "$ROOT_DIR/scripts/install_hourglass.sh" remove
    cleanup_legacy_plasma98
    rm -f  "$LOCAL_SHARE/color-schemes/${THEME_ID}.colors"
    rm -rf "$LOCAL_SHARE/aurorae/themes/${THEME_ID}"
    rm -rf "$LOCAL_SHARE/icons/${THEME_ID}"
    rm -rf "$LOCAL_SHARE/icons/${THEME_ID}-Cursors"
    rm -rf "$HOME/.icons/${THEME_ID}-Cursors"
    rm -rf "$LOCAL_SHARE/plasma/desktoptheme/${THEME_ID}"
    rm -rf "$LOCAL_SHARE/plasma/look-and-feel/${LNF_ID}"
    rm -rf "$LOCAL_SHARE/plasma/shells/org.kde.plasma.desktop"
    rm -rf "$LOCAL_SHARE/plasma/plasmoids/${START_APPLET_ID}"
    rm -rf "$LOCAL_SHARE/plasma/plasmoids/org.plasma2000.quicklaunch"
    rm -rf "$LOCAL_SHARE/plasma/plasmoids/org.plasma2000.traydivider"
    rm -rf "$LOCAL_SHARE/plasma/plasmoids/org.kde.desktopcontainment"
    rm -rf "$LOCAL_SHARE/kwin/tabbox/plasma2000"
    rm -rf "$LOCAL_SHARE/sounds/${THEME_ID}"
    rm -f  "$LOCAL_SHARE/applications/systemsettings.desktop"
    rm -f  "$LOCAL_SHARE/applications/org.kde.dolphin.desktop"
    rm -f  "$LOCAL_SHARE/applications/org.kde.konsole.desktop"
    rm -rf "$LOCAL_SHARE/themes/${THEME_ID}"
    rm -rf "$HOME/.themes/${THEME_ID}"
    rm -f  "$CONFIG_HOME/gtk-3.0/gtk.css"
    rm -f  "$CONFIG_HOME/gtk-4.0/gtk.css"
    rm -f  "$LOCAL_SHARE/konsole/${THEME_ID}-"*.colorscheme
    rm -rf "$LOCAL_SHARE/wallpapers/${THEME_ID}-"*
    rm -rf "$CONFIG_HOME/Kvantum/${THEME_ID}"
    rm -rf "$CONFIG_HOME/Kvantum/${THEME_ID}-Dolphin"
    rm -f  "$CONFIG_HOME/ghostty/themes/${THEME_ID}-"*
    rm -f  "$CONFIG_HOME/ghostty/plasma2000.conf"
    rm -f  "$CONFIG_HOME/alacritty/themes/${THEME_ID}-"*.toml
    rm -rf "$HOME/.antigravity-ide/extensions/plasma2000-theme"
    rm -rf "$HOME/.vscode/extensions/plasma2000-theme"
    rm -rf "$HOME/.vscode-oss/extensions/plasma2000-theme"
    for dc_root in \
        "$CONFIG_HOME/vesktop" \
        "$HOME/.var/app/dev.vencord.Vesktop/config/vesktop" \
        "$CONFIG_HOME/Vencord" \
        "$CONFIG_HOME/Equibop" \
        "$HOME/.var/app/io.github.equicord.equibop/config/Equibop" \
        "$CONFIG_HOME/BetterDiscord"; do
        rm -f "$dc_root/themes/Plasma2000-Classic.theme.css" "$dc_root/themes/Plasma2000-SlateNight.theme.css"
        if [[ -f "$dc_root/settings/settings.json" ]]; then
            python3 - "$dc_root/settings/settings.json" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
try:
    data = json.loads(p.read_text(encoding="utf-8"))
except Exception:
    sys.exit(0)
if isinstance(data, dict) and isinstance(data.get("enabledThemes"), list):
    new_themes = [t for t in data["enabledThemes"] if t not in ("Plasma2000-Classic.theme.css", "Plasma2000-SlateNight.theme.css")]
    if new_themes != data["enabledThemes"]:
        data["enabledThemes"] = new_themes
        p.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")
PY
        fi
    done
    manage_kwin_native_frames remove
    echo "Uninstalled Plasma2000 cleanly."
    exit 0
fi

if [[ "$(id -u)" -eq 0 ]]; then
    if [[ "$DO_SYSTEM" != true ]]; then
        echo "Error: Do not run ./install.sh as root for user installation." >&2
        echo "  User install/apply:  ./install.sh --apply --restart-shell" >&2
        echo "  SDDM & Plymouth:     sudo ./install.sh --system --skip-build" >&2
        exit 1
    fi
    if [[ "$DO_APPLY" == true ]]; then
        echo "Error: Do not combine --apply/--apply-layout with sudo (Plasma D-Bus requires your user session)." >&2
        echo "  Step 1 (user):  ./install.sh --apply --restart-shell" >&2
        echo "  Step 2 (root):  sudo ./install.sh --system --skip-build" >&2
        exit 1
    fi
fi

if [[ "$DO_SYSTEM" == true && "$(id -u)" -eq 0 ]]; then
    if [[ ! -d "$DIST_DIR" ]]; then
        echo "Error: dist/ not found. Build first as your normal user: python3 scripts/build.py --clean" >&2
        exit 1
    fi
    echo "Installing system-wide Plasma2000 SDDM, Cursors & Plymouth themes ..."
    if [[ -d "$DIST_DIR/sddm/themes/${THEME_ID}" ]]; then
        mkdir -p /usr/share/sddm/themes
        rm -rf "/usr/share/sddm/themes/${THEME_ID}"
        cp -r "$DIST_DIR/sddm/themes/${THEME_ID}" /usr/share/sddm/themes/
        echo "  [ok] Installed SDDM theme -> /usr/share/sddm/themes/${THEME_ID}"
    fi
    if [[ -d "$DIST_DIR/icons/${THEME_ID}-Cursors" ]]; then
        mkdir -p /usr/share/icons
        rm -rf "/usr/share/icons/${THEME_ID}-Cursors"
        cp -a "$DIST_DIR/icons/${THEME_ID}-Cursors" /usr/share/icons/
        echo "  [ok] Installed system cursors -> /usr/share/icons/${THEME_ID}-Cursors"
    fi
    if [[ -d "$DIST_DIR/plymouth/themes/plasma2000" ]]; then
        mkdir -p /usr/share/plymouth/themes
        rm -rf /usr/share/plymouth/themes/plasma2000
        cp -r "$DIST_DIR/plymouth/themes/plasma2000" /usr/share/plymouth/themes/
        echo "  [ok] Installed Plymouth theme -> /usr/share/plymouth/themes/plasma2000"
    fi
    echo "System themes installed."
    echo "  - SDDM:     Set Current=${THEME_ID} in /etc/sddm.conf.d/plasma2000.conf (or System Settings -> Login Screen (SDDM))"
    echo "  - Plymouth: sudo plymouth-set-default-theme -R plasma2000"
    exit 0
fi

if [[ "$SKIP_BUILD" == false || ! -d "$DIST_DIR" ]]; then
    python3 "$ROOT_DIR/scripts/build.py" --clean
fi

echo "Installing Plasma2000 (Windows 2000 Theme Suite) ..."
cleanup_legacy_plasma98

mkdir -p \
    "$LOCAL_SHARE/color-schemes" \
    "$LOCAL_SHARE/aurorae/themes" \
    "$LOCAL_SHARE/icons" \
    "$LOCAL_SHARE/plasma/desktoptheme" \
    "$LOCAL_SHARE/plasma/look-and-feel" \
    "$LOCAL_SHARE/plasma/plasmoids" \
    "$LOCAL_SHARE/kwin/tabbox" \
    "$LOCAL_SHARE/sounds" \
    "$LOCAL_SHARE/themes" \
    "$LOCAL_SHARE/konsole" \
    "$LOCAL_SHARE/wallpapers" \
    "$CONFIG_HOME/Kvantum" \
    "$CONFIG_HOME/ghostty/themes" \
    "$CONFIG_HOME/alacritty/themes"

# Core KDE Shell: Colors, Aurorae, Icons, Cursors, Plasma Style, Start Menu, Desktop Override, Wallpapers, Global Theme
cp -f "$DIST_DIR/color-schemes/${THEME_ID}.colors" "$LOCAL_SHARE/color-schemes/"

rm -rf "$LOCAL_SHARE/aurorae/themes/${THEME_ID}"
cp -r "$DIST_DIR/aurorae/themes/${THEME_ID}" "$LOCAL_SHARE/aurorae/themes/"

rm -rf "$LOCAL_SHARE/icons/${THEME_ID}"
cp -a "$DIST_DIR/icons/${THEME_ID}" "$LOCAL_SHARE/icons/"

rm -rf "$LOCAL_SHARE/icons/${THEME_ID}-Cursors"
cp -a "$DIST_DIR/icons/${THEME_ID}-Cursors" "$LOCAL_SHARE/icons/"
mkdir -p "$HOME/.icons"
rm -rf "$HOME/.icons/${THEME_ID}-Cursors"
cp -a "$DIST_DIR/icons/${THEME_ID}-Cursors" "$HOME/.icons/"

rm -rf "$LOCAL_SHARE/plasma/desktoptheme/${THEME_ID}"
cp -r "$DIST_DIR/plasma/desktoptheme/${THEME_ID}" "$LOCAL_SHARE/plasma/desktoptheme/"

rm -rf "$LOCAL_SHARE/plasma/plasmoids/${START_APPLET_ID}"
cp -r "$DIST_DIR/plasma/plasmoids/${START_APPLET_ID}" "$LOCAL_SHARE/plasma/plasmoids/"

for tb_applet in org.plasma2000.quicklaunch org.plasma2000.traydivider; do
    if [[ -d "$DIST_DIR/plasma/plasmoids/$tb_applet" ]]; then
        rm -rf "$LOCAL_SHARE/plasma/plasmoids/$tb_applet"
        cp -r "$DIST_DIR/plasma/plasmoids/$tb_applet" "$LOCAL_SHARE/plasma/plasmoids/"
    fi
done

if [[ -d "$DIST_DIR/plasma/plasmoids/org.kde.desktopcontainment" ]]; then
    rm -rf "$LOCAL_SHARE/plasma/plasmoids/org.kde.desktopcontainment"
    rm -f  "$LOCAL_SHARE/applications/systemsettings.desktop"
    cp -r "$DIST_DIR/plasma/plasmoids/org.kde.desktopcontainment" "$LOCAL_SHARE/plasma/plasmoids/"
fi

rm -rf "$LOCAL_SHARE/plasma/look-and-feel/${LNF_ID}"
cp -r "$DIST_DIR/plasma/look-and-feel/${LNF_ID}" "$LOCAL_SHARE/plasma/look-and-feel/"

# Plasma 6.6+ moved Logout (ksmserver-logout-greeter) and Lock Screen (kscreenlocker_greet)
# from Plasma/LookAndFeel into Plasma/Shell (org.kde.plasma.desktop). Copy the system shell
# package (~500 KB) cleanly (KPackage rejects symlinks outside the package root) and replace
# contents/logout/ and contents/lockscreen/LockScreen.qml with Plasma2000's Win2000 dialogs.
SYS_SHELL="/usr/share/plasma/shells/org.kde.plasma.desktop"
if [[ -d "$SYS_SHELL/contents/logout" || -d "$SYS_SHELL/contents/lockscreen" ]]; then
    USER_SHELL="$LOCAL_SHARE/plasma/shells/org.kde.plasma.desktop"
    rm -rf "$USER_SHELL"
    mkdir -p "$LOCAL_SHARE/plasma/shells"
    cp -r "$SYS_SHELL" "$USER_SHELL"
    if [[ -d "$DIST_DIR/plasma/look-and-feel/${LNF_ID}/contents/logout" ]]; then
        rm -rf "$USER_SHELL/contents/logout"
        cp -r "$DIST_DIR/plasma/look-and-feel/${LNF_ID}/contents/logout" "$USER_SHELL/contents/logout"
    fi
    if [[ -d "$DIST_DIR/plasma/look-and-feel/${LNF_ID}/contents/lockscreen" ]]; then
        cp -f "$DIST_DIR/plasma/look-and-feel/${LNF_ID}/contents/lockscreen/"* "$USER_SHELL/contents/lockscreen/"
    fi
fi

if [[ -d "$DIST_DIR/kwin/tabbox/plasma2000" ]]; then
    rm -rf "$LOCAL_SHARE/kwin/tabbox/plasma2000"
    cp -r "$DIST_DIR/kwin/tabbox/plasma2000" "$LOCAL_SHARE/kwin/tabbox/"
fi

if [[ "$DO_APPLY" == true ]]; then
    bash "$ROOT_DIR/scripts/install_hourglass.sh" apply
else
    bash "$ROOT_DIR/scripts/install_hourglass.sh" install
fi

if [[ -d "$DIST_DIR/sounds/${THEME_ID}" ]]; then
    rm -rf "$LOCAL_SHARE/sounds/${THEME_ID}"
    cp -a "$DIST_DIR/sounds/${THEME_ID}" "$LOCAL_SHARE/sounds/"
fi

if [[ "$DO_SYSTEM" == true ]]; then
    if [[ "$(id -u)" -ne 0 ]]; then
        echo "  [info] --system requires root privileges (re-run with: sudo ./install.sh --system --skip-build)" >&2
        exit 1
    fi
    if [[ -d "$DIST_DIR/sddm/themes/${THEME_ID}" ]]; then
        mkdir -p /usr/share/sddm/themes
        rm -rf "/usr/share/sddm/themes/${THEME_ID}"
        cp -r "$DIST_DIR/sddm/themes/${THEME_ID}" /usr/share/sddm/themes/
        echo "  [ok] Installed SDDM theme -> /usr/share/sddm/themes/${THEME_ID}"
    fi
    if [[ -d "$DIST_DIR/plymouth/themes/plasma2000" ]]; then
        mkdir -p /usr/share/plymouth/themes
        rm -rf /usr/share/plymouth/themes/plasma2000
        cp -r "$DIST_DIR/plymouth/themes/plasma2000" /usr/share/plymouth/themes/
        echo "  [ok] Installed Plymouth theme -> /usr/share/plymouth/themes/plasma2000"
    fi
fi

for wp in "$DIST_DIR"/wallpapers/*; do
    wp_name="$(basename "$wp")"
    rm -rf "$LOCAL_SHARE/wallpapers/$wp_name"
    cp -r "$wp" "$LOCAL_SHARE/wallpapers/"
done

# Qt6 Kvantum, GTK 3/4, Terminals (Konsole, Ghostty, Alacritty), IDE extension
rm -rf "$CONFIG_HOME/Kvantum/${THEME_ID}"
cp -r "$DIST_DIR/Kvantum/${THEME_ID}" "$CONFIG_HOME/Kvantum/"
if [[ -d "$DIST_DIR/Kvantum/${THEME_ID}-Dolphin" ]]; then
    rm -rf "$CONFIG_HOME/Kvantum/${THEME_ID}-Dolphin"
    cp -r "$DIST_DIR/Kvantum/${THEME_ID}-Dolphin" "$CONFIG_HOME/Kvantum/"
fi

rm -rf "$LOCAL_SHARE/themes/${THEME_ID}"
cp -r "$DIST_DIR/themes/${THEME_ID}" "$LOCAL_SHARE/themes/"
mkdir -p "$HOME/.themes"
rm -rf "$HOME/.themes/${THEME_ID}"
cp -r "$DIST_DIR/themes/${THEME_ID}" "$HOME/.themes/"

cp -f "$DIST_DIR/konsole/"*.colorscheme "$LOCAL_SHARE/konsole/"
cp -f "$DIST_DIR/apps/ghostty/themes/"* "$CONFIG_HOME/ghostty/themes/"
cp -f "$DIST_DIR/apps/ghostty/plasma2000.conf" "$CONFIG_HOME/ghostty/plasma2000.conf"
cp -f "$DIST_DIR/apps/alacritty/"*.toml "$CONFIG_HOME/alacritty/themes/"

# Update Ghostty config.ghostty reference cleanly if migrating from plasma98.conf
if [[ -f "$CONFIG_HOME/ghostty/config.ghostty" ]]; then
    sed -i 's/config-file = plasma98\.conf/config-file = plasma2000.conf/g' "$CONFIG_HOME/ghostty/config.ghostty"
fi

# Install VS Code / Antigravity IDE color theme extension wherever those dirs exist
for ide_dir in "$HOME/.antigravity-ide" "$HOME/.vscode" "$HOME/.vscode-oss"; do
    if [[ -d "$ide_dir" ]]; then
        mkdir -p "$ide_dir/extensions"
        rm -rf "$ide_dir/extensions/plasma2000-theme"
        cp -r "$DIST_DIR/apps/vscode-extension/plasma2000-theme" "$ide_dir/extensions/"
        echo "  [ok] Installed IDE theme extension -> $ide_dir/extensions/plasma2000-theme"
    fi
done

# Update Antigravity IDE / VS Code settings: migrate theme name & disable duplicate custom titlebar
for ide_settings in "$CONFIG_HOME/Antigravity IDE/User/settings.json" "$CONFIG_HOME/Code/User/settings.json"; do
    if [[ -f "$ide_settings" ]]; then
        sed -i 's/Plasma98 Slate Night/Plasma2000 Slate Night/g; s/Plasma98 Classic/Plasma2000 Classic/g' "$ide_settings"
        python3 - "$ide_settings" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
try:
    data = json.loads(p.read_text(encoding="utf-8"))
except Exception:
    sys.exit(0)
if isinstance(data, dict):
    data["window.titleBarStyle"] = "native"
    data["window.customTitleBarVisibility"] = "never"
    p.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")
PY
    fi
done

# Optional Firefox userChrome.css + user.js installation
if [[ "$DO_FIREFOX" == true ]]; then
    ff_installed=false
    for ff_root in "$CONFIG_HOME/mozilla/firefox" "$HOME/.mozilla/firefox"; do
        if [[ -d "$ff_root" ]]; then
            for prof in "$ff_root"/*.default* "$ff_root"/*.dev-edition*; do
                if [[ -d "$prof" ]]; then
                    mkdir -p "$prof/chrome"
                    cp -f "$DIST_DIR/apps/firefox/userChrome.css" "$prof/chrome/userChrome.css"
                    user_js="$prof/user.js"
                    if [[ -f "$user_js" ]]; then
                        sed -i '/\/\/ Plasma98 start/,/\/\/ Plasma98 end/d' "$user_js"
                        sed -i '/\/\/ Plasma2000 start/,/\/\/ Plasma2000 end/d' "$user_js"
                    fi
                    cat >> "$user_js" <<'FFEOF'
// Plasma2000 start
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
user_pref("browser.tabs.inTitlebar", 0);
user_pref("browser.compactmode.show", true);
user_pref("browser.uidensity", 1);
user_pref("widget.gtk.overlay-scrollbars.enabled", false);
user_pref("widget.non-native-theme.scrollbar.style", 4);
// Plasma2000 end
FFEOF
                    echo "  [ok] Installed Firefox userChrome.css + user.js -> $prof"
                    ff_installed=true
                fi
            done
        fi
    done
    if [[ "$ff_installed" == false ]]; then
        echo "  [info] No default Firefox profile found automatically. Copy dist/apps/firefox/userChrome.css into <profile>/chrome/."
    fi
fi

# Optional Discord / Vesktop / Vencord / BetterDiscord .theme.css installation
if [[ "$DO_DISCORD" == true ]]; then
    dc_installed=false
    for dc_root in \
        "$CONFIG_HOME/vesktop" \
        "$HOME/.var/app/dev.vencord.Vesktop/config/vesktop" \
        "$CONFIG_HOME/Vencord" \
        "$CONFIG_HOME/Equibop" \
        "$HOME/.var/app/io.github.equicord.equibop/config/Equibop" \
        "$CONFIG_HOME/BetterDiscord"; do
        if [[ -d "$dc_root" ]]; then
            mkdir -p "$dc_root/themes"
            cp -f "$DIST_DIR/apps/discord/Plasma2000-Classic.theme.css" "$dc_root/themes/"
            cp -f "$DIST_DIR/apps/discord/Plasma2000-SlateNight.theme.css" "$dc_root/themes/"
            if [[ -f "$dc_root/settings/settings.json" ]]; then
                python3 - "$dc_root/settings/settings.json" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
try:
    data = json.loads(p.read_text(encoding="utf-8"))
except Exception:
    sys.exit(0)
if isinstance(data, dict):
    enabled = data.get("enabledThemes")
    if not isinstance(enabled, list):
        enabled = []
    if "Plasma2000-Classic.theme.css" not in enabled and "Plasma2000-SlateNight.theme.css" not in enabled:
        enabled.append("Plasma2000-Classic.theme.css")
    data["enabledThemes"] = enabled
    if "nativeTitleBar" in data:
        data["nativeTitleBar"] = True
    p.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")
PY
            fi
            # Enable native KWin titlebar & sharp 0px corners on Vesktop / Equibop
            if [[ "$(basename "$dc_root")" == "vesktop" || "$(basename "$dc_root")" == "Equibop" ]]; then
                python3 - "$dc_root/settings.json" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
data = {}
if p.exists():
    try:
        loaded = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            data = loaded
    except Exception:
        pass
data["nativeTitleBar"] = True
data["enableRoundedCorners"] = False
data["enableShadow"] = False
p.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")
PY
            fi
            echo "  [ok] Installed Discord themes (Classic + SlateNight) -> $dc_root/themes"
            dc_installed=true
        fi
    done
    if [[ "$dc_installed" == false ]]; then
        echo "  [info] No Vesktop/Vencord/Equibop/BetterDiscord directory found. Copy dist/apps/discord/*.theme.css into your client's themes/ folder."
    fi
fi

# Optional KWin Window Rules forcing native Plasma2000 frames on CSD Electron/CEF apps
if [[ "$DO_NATIVE_FRAMES" == true ]]; then
    manage_kwin_native_frames apply "$NATIVE_FRAME_APPS"
fi

# Crisp Arial/Tahoma-metric UI font (Liberation Sans Regular 9pt / Bold 9pt titlebars)
UI_FONT="Liberation Sans"
ACTIVE_ICON_THEME="$THEME_ID"

# Dedicated user-local System Settings launcher with authentic Win2000 Control Panel icon
# (avoids overriding preferences-system which would hijack System Settings sub-category icons!)
if [[ -f /usr/share/applications/systemsettings.desktop ]]; then
    mkdir -p "$LOCAL_SHARE/applications"
    cp -f /usr/share/applications/systemsettings.desktop "$LOCAL_SHARE/applications/systemsettings.desktop"
    sed -i 's/^Icon=.*/Icon=plasma2000-control-panel/' "$LOCAL_SHARE/applications/systemsettings.desktop"
fi

# Dedicated user-local Dolphin launcher applying authentic Win2000 2px sunken viewport & Places bevels
if [[ -f /usr/share/applications/org.kde.dolphin.desktop && -f "$CONFIG_HOME/Kvantum/${THEME_ID}/dolphin.qss" ]]; then
    mkdir -p "$LOCAL_SHARE/applications"
    cp -f /usr/share/applications/org.kde.dolphin.desktop "$LOCAL_SHARE/applications/org.kde.dolphin.desktop"
    sed -i "s|^Exec=dolphin |Exec=dolphin -stylesheet ${CONFIG_HOME}/Kvantum/${THEME_ID}/dolphin.qss |" "$LOCAL_SHARE/applications/org.kde.dolphin.desktop"
fi

# Dedicated user-local Konsole launcher applying authentic Win2000 2px sunken terminal viewport bezel
if [[ -f /usr/share/applications/org.kde.konsole.desktop && -f "$CONFIG_HOME/Kvantum/${THEME_ID}/konsole.qss" ]]; then
    mkdir -p "$LOCAL_SHARE/applications"
    cp -f /usr/share/applications/org.kde.konsole.desktop "$LOCAL_SHARE/applications/org.kde.konsole.desktop"
    sed -i "s|^Exec=konsole\$|Exec=konsole -stylesheet ${CONFIG_HOME}/Kvantum/${THEME_ID}/konsole.qss|" "$LOCAL_SHARE/applications/org.kde.konsole.desktop"
fi

# Clear Plasma SVG & icon caches so updates take effect immediately
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}"/plasma_theme_${THEME_ID}*.kcache 2>/dev/null || true
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}"/plasma_theme_Plasma98*.kcache 2>/dev/null || true
rm -f "${XDG_CACHE_HOME:-$HOME/.cache}"/icon-cache.kcache 2>/dev/null || true
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "$LOCAL_SHARE/icons/${THEME_ID}" >/dev/null 2>&1 || true
fi

echo "Installed Plasma2000 components successfully."

if [[ "$DO_APPLY" == true ]]; then
    echo "Applying Plasma2000..."

    if [[ "$DO_APPLY_LAYOUT" == true ]] && command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
        plasma-apply-lookandfeel -a "$LNF_ID" --layout || true
    else
        if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
            plasma-apply-colorscheme BreezeLight >/dev/null 2>&1 || true
            plasma-apply-colorscheme "$THEME_ID" || true
        fi
        if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
            plasma-apply-desktoptheme "$THEME_ID" || true
        fi
        if [[ -x /usr/lib/plasma-changeicons ]]; then
            /usr/lib/plasma-changeicons breeze >/dev/null 2>&1 || true
            /usr/lib/plasma-changeicons "$ACTIVE_ICON_THEME" || true
        elif command -v kwriteconfig6 >/dev/null 2>&1; then
            kwriteconfig6 --file kdeglobals --group Icons --key Theme "$ACTIVE_ICON_THEME"
        fi
        if command -v plasma-apply-wallpaperimage >/dev/null 2>&1; then
            plasma-apply-wallpaperimage "$LOCAL_SHARE/wallpapers/${THEME_ID}-Blue/contents/images/3840x2160.png" || true
        fi
    fi

    # Apply crisp authentic Win2000 font hierarchy (10-field QFont: 50=Regular, 75=Bold)
    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kdeglobals --group General --key font "${UI_FONT},9,-1,5,50,0,0,0,0,0"
        kwriteconfig6 --file kdeglobals --group General --key fixed "Liberation Mono,9,-1,5,50,0,0,0,0,0"
        kwriteconfig6 --file kdeglobals --group General --key menuFont "${UI_FONT},9,-1,5,50,0,0,0,0,0"
        kwriteconfig6 --file kdeglobals --group General --key toolBarFont "${UI_FONT},9,-1,5,50,0,0,0,0,0"
        kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont "${UI_FONT},8,-1,5,50,0,0,0,0,0"
        kwriteconfig6 --file kdeglobals --group WM --key activeFont "${UI_FONT},9,-1,5,75,0,0,0,0,0"
        kwriteconfig6 --file kdeglobals --group KDE --key ShowIconsOnPushButtons false
        kwriteconfig6 --file dolphinrc --group General --key ShowStatusBar FullWidth
        kwriteconfig6 --file dolphinrc --group MainWindow --key MenuBar Enabled
        echo "  [ok] Applied authentic Win2000 fonts (${UI_FONT} Regular 9pt / Bold titlebars), iconless dialog buttons & Dolphin classic chrome"
    fi

    # Patch live Plasma taskbar config: compact Win2000 clock font (9pt), tight 16x16 system tray,
    # and remove trailing Show Desktop from right of clock (now lives in Quick Launch on bottom-left!)
    APPLETSRC="$CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc"
    if [[ -f "$APPLETSRC" ]]; then
        if [[ "$DO_RESTART_SHELL" == true ]] && command -v systemctl >/dev/null 2>&1; then
            systemctl --user stop plasma-plasmashell.service || true
            sleep 0.4
        fi
        python3 - "$APPLETSRC" <<'PY'
import re, sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")

# Parse into ordered (header, lines) sections so we preserve all user settings cleanly
sections: list[tuple[str, list[str]]] = []
cur_hdr = ""
cur_lines: list[str] = []
for line in text.splitlines():
    if line.startswith("[") and line.endswith("]"):
        sections.append((cur_hdr, cur_lines))
        cur_hdr = line
        cur_lines = []
    else:
        cur_lines.append(line)
sections.append((cur_hdr, cur_lines))

def get_kv(lines: list[str], key: str) -> str | None:
    prefix = key + "="
    for ln in lines:
        if ln.startswith(prefix):
            return ln[len(prefix):]
    return None

def set_kv(lines: list[str], key: str, val: str) -> None:
    prefix = key + "="
    for i, ln in enumerate(lines):
        if ln.startswith(prefix):
            lines[i] = f"{key}={val}"
            return
    # Insert before trailing blank lines
    idx = len(lines)
    while idx > 0 and lines[idx - 1] == "":
        idx -= 1
    lines.insert(idx, f"{key}={val}")

# Find panel & desktop containment IDs and target applet IDs
panel_ids: set[str] = set()
folder_ids: set[str] = set()
clock_applets: list[tuple[str, str]] = []
tray_applets: list[tuple[str, str]] = []
showdesktop_applets: list[tuple[str, str]] = []

for hdr, lines in sections:
    m_cont = re.match(r"^\[Containments\]\[(\d+)\]$", hdr)
    if m_cont:
        cplug = get_kv(lines, "plugin")
        if cplug == "org.kde.panel":
            panel_ids.add(m_cont.group(1))
        elif cplug == "org.kde.plasma.folder":
            folder_ids.add(m_cont.group(1))
    m_app = re.match(r"^\[Containments\]\[(\d+)\]\[Applets\]\[(\d+)\]$", hdr)
    if m_app:
        cid, aid = m_app.group(1), m_app.group(2)
        plug = get_kv(lines, "plugin")
        if plug == "org.kde.plasma.digitalclock":
            clock_applets.append((cid, aid))
        elif plug == "org.kde.plasma.systemtray":
            tray_applets.append((cid, aid))
        elif plug == "org.kde.plasma.showdesktop":
            showdesktop_applets.append((cid, aid))

def ensure_section(hdr_name: str) -> list[str]:
    for h, lns in sections:
        if h == hdr_name:
            return lns
    new_lines: list[str] = [""]
    sections.append((hdr_name, new_lines))
    return new_lines

for cid, aid in clock_applets:
    lns = ensure_section(f"[Containments][{cid}][Applets][{aid}][Configuration][Appearance]")
    set_kv(lns, "autoFontAndSize", "false")
    set_kv(lns, "fontFamily", "Liberation Sans")
    set_kv(lns, "fontSize", "9")
    set_kv(lns, "fontWeight", "400")
    set_kv(lns, "showDate", "false")

for cid, aid in tray_applets:
    lns = ensure_section(f"[Containments][{cid}][Applets][{aid}][Configuration][General]")
    set_kv(lns, "iconSpacing", "0")
    set_kv(lns, "scaleIconsToFit", "false")

# Set classic Windows 2000 32x32px desktop icon size (iconSize=1) on Folder View desktops
for fid in sorted(folder_ids):
    lns = ensure_section(f"[Containments][{fid}][General]")
    set_kv(lns, "iconSize", "1")

# Remove trailing showdesktop from panel AppletOrder & sections (now inside org.plasma2000.quicklaunch)
remove_prefixes = tuple(f"[Containments][{cid}][Applets][{aid}]" for cid, aid in showdesktop_applets if cid in panel_ids)
remove_ids_by_panel: dict[str, set[str]] = {}
for cid, aid in showdesktop_applets:
    if cid in panel_ids:
        remove_ids_by_panel.setdefault(cid, set()).add(aid)

new_sections: list[tuple[str, list[str]]] = []
for hdr, lines in sections:
    if remove_prefixes and any(hdr == p or hdr.startswith(p + "[") for p in remove_prefixes):
        continue
    m_gen = re.match(r"^\[Containments\]\[(\d+)\]\[General\]$", hdr)
    if m_gen and m_gen.group(1) in remove_ids_by_panel:
        order = get_kv(lines, "AppletOrder")
        if order:
            rm = remove_ids_by_panel[m_gen.group(1)]
            parts = [x for x in order.split(";") if x and x not in rm]
            set_kv(lines, "AppletOrder", ";".join(parts))
    new_sections.append((hdr, lines))

out_lines: list[str] = []
for hdr, lines in new_sections:
    if hdr:
        out_lines.append(hdr)
    out_lines.extend(lines)
path.write_text("\n".join(out_lines).rstrip("\n") + "\n", encoding="utf-8")
PY
        echo "  [ok] Tuned taskbar digitalclock (9pt), compact 16x16 systemtray, 32px desktop icons, and moved Show Desktop into Quick Launch"
    fi

    # Seed classic Windows 2000 desktop shortcuts (My Documents, My Computer, Recycle Bin) if absent
    DESKTOP_DIR="${XDG_DESKTOP_DIR:-$HOME/Desktop}"
    if [[ -d "$DESKTOP_DIR" ]]; then
        DOLPHIN_CMD="dolphin -stylesheet ${CONFIG_HOME}/Kvantum/${THEME_ID}/dolphin.qss"
        if [[ ! -f "$DESKTOP_DIR/My Documents.desktop" ]]; then
            cat > "$DESKTOP_DIR/My Documents.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=My Documents
Icon=folder-documents
Exec=${DOLPHIN_CMD} ${HOME}/Documents
Comment=Open My Documents
EOF
            chmod +x "$DESKTOP_DIR/My Documents.desktop"
        fi
        if [[ ! -f "$DESKTOP_DIR/My Computer.desktop" ]]; then
            cat > "$DESKTOP_DIR/My Computer.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=My Computer
Icon=computer
Exec=${DOLPHIN_CMD} /
Comment=Browse files and drives
EOF
            chmod +x "$DESKTOP_DIR/My Computer.desktop"
        fi
        if [[ ! -f "$DESKTOP_DIR/Recycle Bin.desktop" ]]; then
            cat > "$DESKTOP_DIR/Recycle Bin.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Recycle Bin
Icon=user-trash
Exec=${DOLPHIN_CMD} trash:/
Comment=Contains removed files
EOF
            chmod +x "$DESKTOP_DIR/Recycle Bin.desktop"
        fi
        echo "  [ok] Ensured classic Win2000 desktop icons (My Documents, My Computer, Recycle Bin)"
    fi

    # Apply Plasma2000 crisp 4K Win2000 cursor theme
    if command -v plasma-apply-cursortheme >/dev/null 2>&1; then
        plasma-apply-cursortheme "${THEME_ID}-Cursors" && echo "  [ok] Applied Win2000 cursor theme (${THEME_ID}-Cursors)" || true
    elif command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kcminputrc --group Mouse --key cursorTheme "${THEME_ID}-Cursors"
    fi

    # Apply Kvantum Qt6 widget style (+ per-app Dolphin variant for crisp QSS contrast)
    if command -v kvantummanager >/dev/null 2>&1; then
        kvantummanager --set "$THEME_ID" >/dev/null 2>&1 || true
        if command -v kwriteconfig6 >/dev/null 2>&1; then
            kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle kvantum
            kwriteconfig6 --file "$CONFIG_HOME/Kvantum/kvantum.kvconfig" --group Applications --key "${THEME_ID}-Dolphin" dolphin
        fi
        echo "  [ok] Applied Kvantum Qt6 style ($THEME_ID + ${THEME_ID}-Dolphin)"
    fi

    # Apply GTK 3 & GTK 4 theme
    mkdir -p "$CONFIG_HOME/gtk-3.0" "$CONFIG_HOME/gtk-4.0"
    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file "$CONFIG_HOME/gtk-3.0/settings.ini" --group Settings --key gtk-theme-name "$THEME_ID"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-3.0/settings.ini" --group Settings --key gtk-icon-theme-name "$ACTIVE_ICON_THEME"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-3.0/settings.ini" --group Settings --key gtk-cursor-theme-name "${THEME_ID}-Cursors"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-3.0/settings.ini" --group Settings --key gtk-cursor-theme-size 24
        kwriteconfig6 --file "$CONFIG_HOME/gtk-3.0/settings.ini" --group Settings --key gtk-font-name "${UI_FONT} 9"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-3.0/settings.ini" --group Settings --key gtk-application-prefer-dark-theme false
        kwriteconfig6 --file "$CONFIG_HOME/gtk-4.0/settings.ini" --group Settings --key gtk-theme-name "$THEME_ID"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-4.0/settings.ini" --group Settings --key gtk-icon-theme-name "$ACTIVE_ICON_THEME"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-4.0/settings.ini" --group Settings --key gtk-cursor-theme-name "${THEME_ID}-Cursors"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-4.0/settings.ini" --group Settings --key gtk-cursor-theme-size 24
        kwriteconfig6 --file "$CONFIG_HOME/gtk-4.0/settings.ini" --group Settings --key gtk-font-name "${UI_FONT} 9"
        kwriteconfig6 --file "$CONFIG_HOME/gtk-4.0/settings.ini" --group Settings --key gtk-application-prefer-dark-theme false
    fi
    cp -f "$DIST_DIR/themes/${THEME_ID}/gtk-3.0/gtk.css" "$CONFIG_HOME/gtk-3.0/gtk.css"
    cp -f "$DIST_DIR/themes/${THEME_ID}/gtk-4.0/gtk.css" "$CONFIG_HOME/gtk-4.0/gtk.css"
    if command -v gsettings >/dev/null 2>&1; then
        gsettings set org.gnome.desktop.interface gtk-theme "$THEME_ID" 2>/dev/null || true
        gsettings set org.gnome.desktop.interface icon-theme "$ACTIVE_ICON_THEME" 2>/dev/null || true
        gsettings set org.gnome.desktop.interface cursor-theme "${THEME_ID}-Cursors" 2>/dev/null || true
        gsettings set org.gnome.desktop.interface cursor-size 24 2>/dev/null || true
        gsettings set org.gnome.desktop.interface font-name "${UI_FONT} 9" 2>/dev/null || true
        gsettings set org.gnome.desktop.interface color-scheme "prefer-light" 2>/dev/null || true
    fi
    echo "  [ok] Applied GTK 3 & GTK 4 theme ($THEME_ID) + gsettings"

    # Apply Aurorae v2 window decoration, Alt+Tab switcher, Splash Screen, and Sound Theme
    if command -v kwriteconfig6 >/dev/null 2>&1; then
        kwriteconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage "$LNF_ID"
        kwriteconfig6 --file ksplashrc --group KSplash --key Engine KSplashQML
        kwriteconfig6 --file ksplashrc --group KSplash --key Theme "$LNF_ID"
        kwriteconfig6 --file kscreenlockerrc --group Greeter --key Theme "$LNF_ID"
        kwriteconfig6 --file kscreenlockerrc --group Greeter --key WallpaperPlugin org.kde.image
        kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "file://${LOCAL_SHARE}/wallpapers/${THEME_ID}-Blue/contents/images/3840x2160.png"
        kwriteconfig6 --file kdeglobals --group Sounds --key Theme "$THEME_ID"
        kwriteconfig6 --file kwinrc --group TabBox --key LayoutName plasma2000
        kwriteconfig6 --file krunnerrc --group General --key FreeFloating true
        echo "  [ok] Applied Win2000 QML Splash Screen, Lock Screen, Logout Screen, Floating KRunner, Alt+Tab switcher (plasma2000), and Sound Theme ($THEME_ID)"

        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
        if command -v qdbus6 >/dev/null 2>&1; then
            qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
        fi
        sleep 0.25
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae.v2
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__${THEME_ID}"
    fi
    if command -v qdbus6 >/dev/null 2>&1; then
        qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    elif command -v qdbus >/dev/null 2>&1; then
        qdbus org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    fi

    if [[ "$DO_RESTART_SHELL" == true ]] && command -v systemctl >/dev/null 2>&1; then
        systemctl --user start plasma-plasmashell.service || systemctl --user restart plasma-plasmashell.service || true
    fi

    echo "Applied Plasma2000!"
else
    echo "Next step: run './install.sh --apply --firefox --restart-shell'."
fi
