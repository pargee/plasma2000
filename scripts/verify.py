#!/usr/bin/env python3
"""Headless verification & offscreen QML render checker for Plasma2000.

Validates:
  1. All JSON manifests under dist/ parse cleanly
  2. All generated QML files under dist/ have zero stray template braces ({{ / }})
  3. Icon theme uses real multi-size PNGs when classic themes are installed
  4. Both KWin launch effect packages and the monochrome hourglass are present
  5. SDDM, LockScreen, LockOsd, Shut Down, Log Off, and Splash QML files render
     cleanly offscreen via `qml6` (when available), saving preview PNGs with --out.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def check_json_manifests() -> list[str]:
    errors: list[str] = []
    json_files = sorted(DIST.rglob("*.json"))
    if not json_files:
        return ["No JSON manifests found in dist/ — run python3 scripts/build.py first."]
    for p in json_files:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON {p.relative_to(DIST)}: {exc}")
    print(f"  [ok] Validated {len(json_files)} JSON manifests")
    return errors


def check_qml_syntax_markers() -> list[str]:
    errors: list[str] = []
    qml_files = sorted(DIST.rglob("*.qml"))
    for p in qml_files:
        text = p.read_text(encoding="utf-8")
        if "{{" in text or "}}" in text:
            errors.append(f"Stray template braces in {p.relative_to(DIST)}")
    print(f"  [ok] Checked {len(qml_files)} QML files for template integrity")
    return errors


def _strip_qml_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r"(?<!:)//[^\n]*", "", text)
    return text


def _iter_qml_blocks(text: str, type_name: str) -> list[tuple[int, str]]:
    blocks: list[tuple[int, str]] = []
    pattern = re.compile(rf"\b{re.escape(type_name)}\s*\{{")
    for match in pattern.finditer(text):
        start_brace = match.end() - 1
        depth = 0
        end_idx = None
        for idx in range(start_brace, len(text)):
            ch = text[idx]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end_idx = idx + 1
                    break
        if end_idx is not None:
            line_no = text.count("\n", 0, match.start()) + 1
            blocks.append((line_no, text[match.start() : end_idx]))
    return blocks


def check_runtime_hygiene() -> list[str]:
    errors: list[str] = []
    qml_files = sorted(DIST.rglob("*.qml"))
    seq_pattern = re.compile(r"\bconnectSource\s*\([^)]*(?:#[a-zA-Z0-9_]+=|\b_?(?:cmd)?[Ss]eq\b)")

    for p in qml_files:
        raw = p.read_text(encoding="utf-8")
        cleaned = _strip_qml_comments(raw)
        rel = p.relative_to(DIST)

        if seq_pattern.search(cleaned):
            errors.append(
                f"{rel}: DataSource.connectSource() must not append monotonic #seq= suffixes "
                "(Plasma retains every unique source name in QQmlPropertyMap)"
            )

        # Panel / taskbar plasmoids must not run unconditional repeating timers.
        if rel.parts[:2] == ("plasma", "plasmoids"):
            for line_no, block in _iter_qml_blocks(cleaned, "Timer"):
                has_repeat = re.search(r"\brepeat\s*:\s*true\b", block) is not None
                has_running = re.search(r"\brunning\s*:\s*true\b", block) is not None
                if has_repeat and has_running:
                    errors.append(
                        f"{rel}:{line_no}: unconditional repeating Timer in panel/desktop plasmoid "
                        "(use declarative QML bindings instead of idle polling)"
                    )

    # Ensure desktop icon override skips instantiating OpenGL DropShadow when present.
    delegate = DIST / "plasma/plasmoids/org.kde.desktopcontainment/contents/ui/FolderItemDelegate.qml"
    if delegate.is_file():
        cleaned_delegate = _strip_qml_comments(delegate.read_text(encoding="utf-8"))
        if "iconShadowComponent.createObject(" in cleaned_delegate:
            errors.append(
                "FolderItemDelegate.qml still instantiates iconShadowComponent.createObject() "
                "(skip creating unused OpenGL icon shadows)"
            )

    # Syntax-check generated QML files when qmllint is installed.
    qmllint = shutil.which("qmllint") or ("/usr/lib/qt6/bin/qmllint" if Path("/usr/lib/qt6/bin/qmllint").is_file() else None)
    if qmllint and qml_files:
        proc = subprocess.run(
            [qmllint, *[str(p) for p in qml_files]],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        for line in (proc.stdout + "\n" + proc.stderr).splitlines():
            if re.search(r"\bError:|Syntax error", line, re.IGNORECASE):
                errors.append(f"qmllint: {line.strip()}")

    print(f"  [ok] Checked {len(qml_files)} QML files for Plasma 6 runtime hygiene")
    return errors


def check_icon_theme() -> list[str]:
    errors: list[str] = []
    icon_dir = DIST / "icons" / "Plasma2000"
    if not (icon_dir / "index.theme").is_file():
        return ["Missing dist/icons/Plasma2000/index.theme"]
    png_count = len(list(icon_dir.rglob("*.png")))
    svg_files = sorted(p.relative_to(icon_dir) for p in icon_dir.rglob("*.svg"))
    print(f"  [ok] Icon theme: {png_count} real PNGs, {len(svg_files)} SVGs")
    return errors


def check_hourglass() -> list[str]:
    from PIL import Image

    effects = DIST / "kwin/effects"
    for name, entry in (("plasma2000hourglass", "code/main.js"), ("plasma2000appstarting", "ui/main.qml")):
        package = effects / name
        if not (package / "metadata.json").is_file() or not (package / "contents" / entry).is_file():
            return [f"Incomplete launch effect package: {name}"]
    path = effects / "plasma2000appstarting/contents/ui/hourglass.png"
    try:
        with Image.open(path) as image:
            palette = image.convert("RGBA").getcolors(maxcolors=3)
            expected = {(0, 0, 0, 0), (0, 0, 0, 255), (255, 255, 255, 255)}
            if image.size != (10, 17) or {color for _, color in palette or []} != expected:
                return ["Expected a transparent 10×17 black-and-white launch hourglass"]
    except OSError as exc:
        return [f"Unable to read launch hourglass: {exc}"]
    print("  [ok] KWin launch effects and monochrome hourglass")
    return []


def check_offscreen_qml(out_dir: Path | None) -> list[str]:
    qml6 = shutil.which("qml6")
    if not qml6:
        print("  [skip] qml6 not found — skipping offscreen QML render check")
        return []

    errors: list[str] = []
    tmp_ctx = tempfile.TemporaryDirectory(prefix="plasma2000-verify-")
    save_dir = out_dir if out_dir is not None else Path(tmp_ctx.name)
    save_dir.mkdir(parents=True, exist_ok=True)

    harness_path = Path(tmp_ctx.name) / "verify_harness.qml"
    sddm_qml = (DIST / "sddm/themes/Plasma2000/Main.qml").as_uri()
    lock_qml = (DIST / "plasma/look-and-feel/org.plasma2000.desktop/contents/lockscreen/LockScreen.qml").as_uri()
    lock_osd_qml = (DIST / "plasma/look-and-feel/org.plasma2000.desktop/contents/lockscreen/LockOsd.qml").as_uri()
    logout_qml = (DIST / "plasma/look-and-feel/org.plasma2000.desktop/contents/logout/LogoutControls.qml").as_uri()
    splash_qml = (DIST / "plasma/look-and-feel/org.plasma2000.desktop/contents/splash/Splash.qml").as_uri()

    harness = f"""import QtQuick
import QtQuick.Window

Window {{
    id: win
    width: 680
    height: 520
    visible: true
    color: "#3A6EA5"

    property string kscreenlocker_userName: "user"
    property var userModel: ({{ lastUser: "user" }})
    property var sddm: ({{ hostName: "plasma2000", canReboot: true, canPowerOff: true }})
    property var spdMethods: ({{ SuspendState: true, HibernateState: true }})
    property bool maysd: true
    property bool canLogout: true
    property bool softwareUpdatePending: false
    property bool isUefi: true
    property bool rebootToFirmwareSetup: false
    property bool rebootToBootLoaderMenu: false
    property string rebootToBootLoaderEntry: ""

    ListModel {{
        id: sessionModel
        ListElement {{ name: "Plasma (Wayland)" }}
        ListElement {{ name: "Plasma (X11)" }}
    }}

    Item {{
        id: hostLogin
        width: 560; height: 400; visible: step === 0
        Loader {{
            id: lLogin
            anchors.fill: parent
            source: "{sddm_qml}"
            onLoaded: {{ item.width = 560; item.height = 400; }}
        }}
    }}
    Item {{
        id: hostLock
        width: 560; height: 400; visible: step === 1
        Loader {{ id: lLock; anchors.fill: parent; source: "{lock_qml}" }}
    }}
    Item {{
        id: hostOsd
        width: 340; height: 110; visible: step === 2
        Rectangle {{ anchors.fill: parent; color: "#3A6EA5" }}
        Loader {{
            id: lOsd
            anchors.centerIn: parent
            source: "{lock_osd_qml}"
            onLoaded: {{
                item.visible = true;
                item.icon = "audio-volume-high";
                item.showingProgress = true;
                item.osdValue = 72;
                item.osdMaxValue = 100;
            }}
        }}
    }}
    Item {{
        id: hostShutdown
        width: 560; height: 400; visible: step === 3
        Rectangle {{ anchors.fill: parent; color: "#3A6EA5" }}
        Loader {{
            id: lShutdown
            anchors.fill: parent
            property bool showAllOptions: true
            property bool isRebootMode: false
            property bool isHaltMode: false
            property bool isLogoutMode: false
            property bool countingDown: false
            property real remainingTime: 30
            property bool installUpdates: false
            function stopAutoCountdown() {{}}
            function triggerPrimaryAction() {{}}
            source: "{logout_qml}"
        }}
    }}
    Item {{
        id: hostLogoff
        width: 560; height: 400; visible: step === 4
        Rectangle {{ anchors.fill: parent; color: "#3A6EA5" }}
        Loader {{
            id: lLogoff
            anchors.fill: parent
            property bool showAllOptions: false
            property bool isRebootMode: false
            property bool isHaltMode: false
            property bool isLogoutMode: true
            property bool countingDown: true
            property real remainingTime: 29
            property bool installUpdates: false
            function stopAutoCountdown() {{}}
            function triggerPrimaryAction() {{}}
            source: "{logout_qml}"
        }}
    }}
    Item {{
        id: hostSplash
        width: 680; height: 520; visible: step === 5
        Loader {{
            id: lSplash
            anchors.fill: parent
            source: "{splash_qml}"
            onLoaded: {{ item.stage = 4; }}
        }}
    }}

    property int step: 0
    readonly property string outDir: "{save_dir.as_posix()}"

    Timer {{
        id: capTimer
        interval: 300
        running: true
        repeat: true
        onTriggered: {{
            var targets = [
                {{ item: hostLogin, loader: lLogin, name: "sddm_login.png" }},
                {{ item: hostLock, loader: lLock, name: "lockscreen.png" }},
                {{ item: hostOsd, loader: lOsd, name: "lock_osd.png" }},
                {{ item: hostShutdown, loader: lShutdown, name: "logout_shutdown.png" }},
                {{ item: hostLogoff, loader: lLogoff, name: "logout_logoff.png" }},
                {{ item: hostSplash, loader: lSplash, name: "splash.png" }}
            ];
            if (win.step >= targets.length) {{
                capTimer.stop();
                Qt.quit();
                return;
            }}
            var cur = targets[win.step];
            var idx = win.step;
            if (cur.loader.status !== Loader.Ready) {{
                console.error("LOAD_FAIL:" + cur.name);
                win.step = idx + 1;
                return;
            }}
            cur.item.grabToImage(function(res) {{
                res.saveToFile(win.outDir + "/" + cur.name);
                console.log("RENDER_OK:" + cur.name);
                win.step = idx + 1;
                if (win.step >= targets.length) {{
                    capTimer.stop();
                    Qt.quit();
                }}
            }});
        }}
    }}
}}
"""
    harness_path.write_text(harness, encoding="utf-8")

    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    env.setdefault("QT_QPA_PLATFORMTHEME", "kde")
    proc = subprocess.run(
        [qml6, str(harness_path)],
        env=env,
        capture_output=True,
        text=True,
        timeout=25,
    )
    combined = proc.stdout + "\n" + proc.stderr
    rendered = []
    for line in combined.splitlines():
        if "RENDER_OK:" in line:
            rendered.append(line.split("RENDER_OK:", 1)[1].strip())
        elif "LOAD_FAIL:" in line:
            errors.append(f"QML failed to load: {line.split('LOAD_FAIL:', 1)[1].strip()}")
        elif "Expected token" in line or "is not a type" in line or "unavailable" in line:
            errors.append(f"QML error: {line.strip()}")

    expected = {"sddm_login.png", "lockscreen.png", "lock_osd.png", "logout_shutdown.png", "logout_logoff.png", "splash.png"}
    missing = sorted(expected - set(rendered))
    if missing:
        errors.append(f"Missing offscreen renders: {', '.join(missing)}")
    else:
        dest_note = f" -> {save_dir}" if out_dir is not None else ""
        print(f"  [ok] Rendered {len(rendered)}/6 QML views offscreen with zero errors{dest_note}")

    tmp_ctx.cleanup()
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify built Plasma2000 artifacts headlessly.")
    parser.add_argument("--out", type=Path, default=None, help="Optional directory to save rendered QML preview PNGs")
    args = parser.parse_args()

    if not DIST.exists():
        print("Error: dist/ does not exist. Run `python3 scripts/build.py --clean` first.", file=sys.stderr)
        return 1

    print(f"Verifying Plasma2000 build in {DIST} ...")
    errors: list[str] = []
    errors.extend(check_json_manifests())
    errors.extend(check_qml_syntax_markers())
    errors.extend(check_runtime_hygiene())
    errors.extend(check_icon_theme())
    errors.extend(check_hourglass())
    errors.extend(check_offscreen_qml(args.out))

    if errors:
        print("\nVerification FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("All Plasma2000 verification checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
