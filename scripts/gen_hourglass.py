"""Generate the Plasma2000 application launch indicator for KWin."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image

from common import DIST_DIR, write_json, write_text
from gen_cursors import PALETTE


# Working in Background pairs a small monochrome glass with the normal pointer.
# The larger, standalone wait cursor is a different shape.
LAUNCH_GLASS = (
    "KKKKKKKKKK",
    "KKWWWWWWKK",
    "KKKKKKKKKK",
    ".KWWWWWWK.",
    ".KWWWWWWK.",
    ".KWKKKKWK.",
    ".KKWKKWKK.",
    "..KKWWKK..",
    "...KWKK...",
    "..KKWWKK..",
    ".KKWKWWKK.",
    ".KWWWWWWK.",
    ".KWWKKWWK.",
    ".KWKKKKWK.",
    "KKKKKKKKKK",
    "KKWWWWWWKK",
    "KKKKKKKKKK",
)


# KWin exposes startup signals to JavaScript effects and cursor geometry to
# declarative effects. Load the visual component once, on the first launch.
LAUNCH_JS = """\
"use strict";

const viewId = "plasma2000appstarting";
let indicator = null;
let current = null;
let locked = false;

function captureView(window) {
    const view = window.internalWindow;
    if (view && view.objectName === viewId) indicator = view;
}

function finish() {
    current = null;
    if (indicator && effects.isEffectLoaded(viewId)) indicator.finish();
}

effects.startupAdded.connect(function (id) {
    if (locked) return;
    current = id;
    if (indicator && effects.isEffectLoaded(viewId)) {
        indicator.begin();
        return;
    }

    // The view can outlive the controller when reloading desktop effects.
    if (effects.isEffectLoaded(viewId)) effects.unloadEffect(viewId);
    effects.windowAdded.connect(captureView);
    try {
        effects.loadEffect(viewId);
    } finally {
        effects.windowAdded.disconnect(captureView);
    }
});

effects.startupRemoved.connect(function (id) {
    // An old activation can finish after a newer app has started.
    if (id === current) finish();
});
effects.screenAboutToLock.connect(finish);
effects.screenLockingChanged.connect(function (value) {
    locked = value;
    if (locked) finish();
});
"""


VIEW_QML = """\
import QtQuick
import org.kde.kwin as KWin

// Keep SceneEffect inactive. A full-screen effect would grab keyboard and mouse.
KWin.SceneEffect {
    Window {
        id: indicator
        objectName: "plasma2000appstarting"
        flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
             | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus | Qt.NoDropShadowWindowHint
        color: "transparent"
        property bool kwin_shadow_enabled: false

        width: image.implicitWidth
        height: image.implicitHeight

        Image {
            id: image
            source: "hourglass.png"
            cache: false
            smooth: false
        }

        function place() {
            const p = KWin.Workspace.cursorPos;
            const screen = KWin.Workspace.screenAt(p);
            if (!screen) return;
            const bounds = screen.geometry;
            x = p.x + 13 + width <= bounds.x + bounds.width ? p.x + 13 : p.x - width - 3;
            y = Math.min(p.y + 1, bounds.y + bounds.height - height);
        }

        Connections {
            target: indicator.visible ? KWin.Workspace : null
            function onCursorPosChanged() { indicator.place(); }
        }

        function begin() {
            // Set a valid output position before KWin allocates a surface.
            place();
            show();
            timeout.restart();
        }

        function finish() {
            timeout.stop();
            hide();
        }

        // Match KWin's default expiry for apps that never signal completion.
        Timer { id: timeout; interval: 5000; onTriggered: indicator.finish() }
        Component.onCompleted: begin()
    }
}
"""


def generate_hourglass(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    effects = out_root / "kwin" / "effects"
    for name, api, title in (
        ("plasma2000hourglass", "javascript", "Plasma2000 Hourglass"),
        ("plasma2000appstarting", "declarativescript", "Plasma2000 Working in Background"),
    ):
        metadata = {
            "KPackageStructure": "KWin/Effect",
            "KPlugin": {
                "Authors": [{"Name": meta["author"]}],
                "Category": "Appearance",
                "Description": "Show a classic hourglass beside the pointer while an application starts",
                "EnabledByDefault": False,
                "Id": name,
                "License": meta["license"],
                "Name": title,
                "Version": meta["version"],
            },
            "X-Plasma-API": api,
        }
        if api == "declarativescript":
            metadata["org.kde.kwin.effect"] = {"internal": True}
        write_json(effects / name / "metadata.json", metadata)

    write_text(effects / "plasma2000hourglass/contents/code/main.js", LAUNCH_JS)
    ui = effects / "plasma2000appstarting/contents/ui"
    write_text(ui / "main.qml", VIEW_QML)
    image = Image.new("RGBA", (len(LAUNCH_GLASS[0]), len(LAUNCH_GLASS)))
    image.putdata([PALETTE[pixel] for row in LAUNCH_GLASS for pixel in row])
    image.save(ui / "hourglass.png")
    return effects
