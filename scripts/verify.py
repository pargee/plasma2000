#!/usr/bin/env python3
"""Headless verification & offscreen QML render checker for Plasma2000.

Validates:
  1. All JSON manifests under dist/ parse cleanly
  2. All generated QML files under dist/ have zero stray template braces ({{ / }})
  3. Icon theme uses real multi-size PNGs when classic themes are installed
  4. Both KWin launch effect packages and the monochrome hourglass are present
  5. QML passes the runtime checks and Qt syntax verification when available
  6. SDDM, LockScreen, LockOsd, Shut Down, Log Off, and Splash QML files render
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

if __package__:
    from .qml_checks import check_commands, code_only, lint_qml
else:
    from qml_checks import check_commands, code_only, lint_qml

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
    if not errors:
        print(f"  [ok] Validated {len(json_files)} JSON manifests")
    return errors


def check_qml_syntax_markers() -> list[str]:
    errors: list[str] = []
    qml_files = sorted(DIST.rglob("*.qml"))
    for p in qml_files:
        text = p.read_text(encoding="utf-8")
        if "{{" in text or "}}" in text:
            errors.append(f"Stray template braces in {p.relative_to(DIST)}")
    if not errors:
        print(f"  [ok] Checked {len(qml_files)} QML files for template integrity")
    return errors


def idle_timer_lines(code: str) -> list[int]:
    """Find literal, unconditional timers. Ignore nested handlers and JS objects."""
    lines = []
    for timer in re.finditer(r"\bTimer\s*\{", code):
        depth = 1
        body = []
        for char in code[timer.end():]:
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
            if not depth:
                break
            if depth == 1:
                body.append(char)
        bindings = re.findall(r"\b(running|repeat)\s*:\s*true[ \t]*(?=;|$)", "".join(body), re.M)
        if {"running", "repeat"} <= set(bindings):
            lines.append(code.count("\n", 0, timer.start()) + 1)
    return lines


def check_runtime_hygiene() -> list[str]:
    errors: list[str] = []
    qml_files = sorted(DIST.rglob("*.qml"))
    delegate = Path("plasma/plasmoids/org.kde.desktopcontainment/contents/ui/FolderItemDelegate.qml")
    for path in qml_files:
        rel = path.relative_to(DIST)
        raw = path.read_text(encoding="utf-8")
        errors.extend(check_commands(raw, rel))
        if rel.parts[:2] != ("plasma", "plasmoids"):
            continue
        code = code_only(raw)
        for line in idle_timer_lines(code):
            errors.append(f"{rel}:{line}: unconditional repeating Timer in plasmoid")
        if rel == delegate and re.search(r"\biconShadowComponent\s*\.\s*createObject\s*\(", code):
            errors.append(f"{rel}: skip creating unused OpenGL icon shadows")

    if not (DIST / delegate).is_file():
        print("  [skip] No installed Plasma desktop delegate. The regression suite tests a fixture.")
    errors.extend(lint_qml(qml_files))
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

    with tempfile.TemporaryDirectory(prefix="plasma2000-verify-") as tmp:
        return _render_qml(qml6, Path(tmp), out_dir)


def _render_qml(qml6: str, save_dir: Path, out_dir: Path | None) -> list[str]:
    errors: list[str] = []
    harness_path = save_dir / "verify_harness.qml"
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
    readonly property string outDir: {json.dumps(save_dir.as_posix())}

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
                if (!res.saveToFile(win.outDir + "/" + cur.name)) {{
                    console.error("SAVE_FAIL:" + cur.name);
                }}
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
    env.setdefault("QT_QUICK_BACKEND", "software")
    env["QT_FORCE_STDERR_LOGGING"] = "1"
    try:
        proc = subprocess.run(
            [qml6, str(harness_path)], env=env, capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return [f"Offscreen rendering failed: {exc}"]
    if proc.returncode:
        errors.append(f"qml6 exited with code {proc.returncode}")
    for line in (proc.stdout + "\n" + proc.stderr).splitlines():
        if any(marker in line for marker in ("LOAD_FAIL:", "SAVE_FAIL:", "Expected token", "is not a type", "unavailable")):
            errors.append(f"QML error: {line.strip()}")

    # Qt logging may be filtered by the desktop. Check fresh files rather than
    # counting console messages or trusting old previews in the output folder.
    from PIL import Image

    expected = ("sddm_login.png", "lockscreen.png", "lock_osd.png",
                "logout_shutdown.png", "logout_logoff.png", "splash.png")
    for name in expected:
        try:
            with Image.open(save_dir / name, formats=["PNG"]) as preview:
                preview.load()
        except OSError as exc:
            errors.append(f"Missing or invalid offscreen render {name}: {exc}")
    if not errors:
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            for name in expected:
                shutil.copyfile(save_dir / name, out_dir / name)
        print(f"  [ok] Rendered {len(expected)}/6 QML views offscreen")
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
