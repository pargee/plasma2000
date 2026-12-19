#!/usr/bin/env bash
# Install just the KWin launch indicator, without changing any panel or cursor settings.
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/dist/kwin/effects"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/kwin/effects"
effect=plasma2000hourglass
view=plasma2000appstarting
controller=(--file kwinrc --group Plugins --key "${effect}Enabled")
previous=(--file kwinrc --group "Effect-$effect" --key PreviousBusyCursor)
busy=(--file klaunchrc --group FeedbackStyle --key BusyCursor)
dbus="$(command -v qdbus6 || command -v qdbus || true)"

kwin_effect() {
    [[ -n "$dbus" ]] && "$dbus" org.kde.KWin /Effects "org.kde.kwin.Effects.$1" "$2" 2>/dev/null
}

unload_hourglass() {
    kwin_effect unloadEffect "$effect" >/dev/null || true
    kwin_effect unloadEffect "$view" >/dev/null || true
}

if [[ "$1" == remove ]]; then
    unload_hourglass
    if command -v kwriteconfig6 >/dev/null && command -v kreadconfig6 >/dev/null; then
        saved="$(kreadconfig6 "${previous[@]}")"
        # Preserve any subsequent changes made in System Settings.
        if [[ -n "$saved" && "$(kreadconfig6 "${busy[@]}")" == false ]]; then
            if [[ "$saved" == unset ]]; then
                kwriteconfig6 "${busy[@]}" --notify --delete
            else
                kwriteconfig6 "${busy[@]}" --notify "$saved"
            fi
        fi
        kwriteconfig6 "${previous[@]}" --delete
        kwriteconfig6 "${controller[@]}" --delete
    fi
    rm -rf "$dest/$effect" "$dest/$view"
    exit 0
fi

if [[ ! -f "$src/$effect/metadata.json" || ! -f "$src/$view/metadata.json" ||
      ! -f "$src/$effect/contents/code/main.js" || ! -f "$src/$view/contents/ui/main.qml" ||
      ! -f "$src/$view/contents/ui/hourglass.png" ]]; then
    echo "  [skip] Rebuild Plasma2000 to install the launch hourglass." >&2
    exit 0
fi
mkdir -p "$dest"
cp -a "$src/$effect" "$src/$view" "$dest/"
[[ "$1" == apply ]] || exit 0

if ! command -v kwriteconfig6 >/dev/null || ! command -v kreadconfig6 >/dev/null; then
    echo "  [skip] KDE configuration tools are required to activate the hourglass." >&2
    exit 0
fi

# Leave KDE's existing feedback intact if the running compositor cannot load the effect.
if kwin_effect isEffectLoaded "$effect" >/dev/null; then
    # KPackage caches its initial list for 20 seconds after KWin starts.
    if [[ "$(kwin_effect isEffectSupported "$view")" != true ]]; then
        echo "  Waiting for KWin to discover the new launch indicator ..."
        for attempt in {1..22}; do
            sleep 1
            [[ "$(kwin_effect isEffectSupported "$view")" == true ]] && break
        done
    fi
    if [[ "$(kwin_effect isEffectSupported "$view")" != true ]]; then
        echo "  [skip] This KWin session does not support the Plasma2000 launch hourglass." >&2
        exit 0
    fi
    unload_hourglass
    if [[ "$(kwin_effect loadEffect "$effect")" != true ]]; then
        echo "  [skip] KWin could not load the Plasma2000 launch hourglass." >&2
        exit 0
    fi
fi

if [[ -z "$(kreadconfig6 "${previous[@]}")" ]]; then
    kwriteconfig6 "${previous[@]}" "$(kreadconfig6 "${busy[@]}" --default unset)"
fi
kwriteconfig6 "${controller[@]}" --type bool true
kwriteconfig6 "${busy[@]}" --notify --type bool false
echo "  [ok] Enabled the Plasma2000 launch hourglass"
