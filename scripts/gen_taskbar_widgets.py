"""Generate authentic Windows 2000 taskbar micro-widgets:
- org.plasma2000.quicklaunch: Classic Win2000 Quick Launch bar framed by authentic
  2px etched vertical separators (#808080 | #FFFFFF) and 3px raised rebar grabber handles
  on both sides, with Show Desktop first + flat-until-hover 1px bevel 16x16 icons, and
  authentic bold-text sync for the active taskbar button.
- org.plasma2000.traydivider: Authentic Win2000 sunken 1px notification-area tray well
  (#808080 top/left, #FFFFFF bottom/right) framing both the System Tray and Digital Clock
  as one continuous recessed box (with etched-divider fallback if placed standalone).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_json, write_text


def _rebar_qml(prefix: str) -> str:
    """QML snippet for a classic Win2000 etched vertical line + 3px raised rebar grabber handle."""
    return f"""        Item {{
            id: {prefix}Rebar
            Layout.preferredWidth: 9
            Layout.minimumWidth: 9
            Layout.maximumWidth: 9
            Layout.fillHeight: true

            // 2px etched vertical separator (#808080 left | #FFFFFF right)
            Rectangle {{ x: 0; y: 1; width: 1; height: Math.max(4, parent.height - 2); color: qlRoot.cShadow }}
            Rectangle {{ x: 1; y: 1; width: 1; height: Math.max(4, parent.height - 2); color: qlRoot.cHighlight }}

            // 3px raised rebar grabber handle (#FFFFFF TL / #808080 BR)
            Item {{
                x: 4
                y: 3
                width: 3
                height: Math.max(4, parent.height - 6)
                Rectangle {{ anchors.fill: parent; color: qlRoot.cFace }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: qlRoot.cHighlight }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: qlRoot.cHighlight }}
                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: qlRoot.cShadow }}
                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: qlRoot.cShadow }}
            }}
        }}"""


def generate_taskbar_widgets(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> list[Path]:
    meta = tokens["meta"]
    c = tokens["colors"]
    out_paths: list[Path] = []

    # -------------------------------------------------------------------------
    # 1. org.plasma2000.quicklaunch (Rebar + Show Desktop + Quick Launch + Rebar)
    # -------------------------------------------------------------------------
    ql_id = "org.plasma2000.quicklaunch"
    ql_dir = ensure_dir(out_root / "plasma" / "plasmoids" / ql_id)
    write_json(
        ql_dir / "metadata.json",
        {
            "KPackageStructure": "Plasma/Applet",
            "KPlugin": {
                "Authors": [{"Name": meta["author"]}],
                "Category": "Application Launchers",
                "Description": "Classic Windows 2000 Quick Launch bar with Show Desktop, 1px hover bevels, and rebar handles",
                "EnabledByDefault": True,
                "Icon": "user-desktop",
                "Id": ql_id,
                "License": meta["license"],
                "Name": "Plasma2000 Quick Launch",
                "Version": meta["version"],
            },
            "X-Plasma-API-Minimum-Version": "6.0",
        },
    )

    ql_qml = f"""import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.private.kicker as Kicker
import org.kde.taskmanager as TaskManager
import org.kde.kirigami as Kirigami

PlasmoidItem {{
    id: qlRoot

    readonly property color cFace: "{c["face"]}"
    readonly property color cFacePressed: "{c["facePressed"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"
    readonly property color cShadow: "{c["bevelShadow"]}"

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    // Native Plasma 6 Show Desktop controller (identical to Win2000 Quick Launch Show Desktop!)
    property bool desktopShown: false
    property var minimizedClients: []
    property var previouslyActive: null

    TaskManager.VirtualDesktopInfo {{ id: virtualDesktopInfo }}
    TaskManager.ActivityInfo {{ id: activityInfo }}

    TaskManager.TasksModel {{
        id: tasksModel
        sortMode: TaskManager.TasksModel.SortLastActivated
        groupMode: TaskManager.TasksModel.GroupDisabled
        onActiveTaskChanged: {{
            if (qlRoot.desktopShown && tasksModel.activeTask.valid) {{
                qlRoot.desktopShown = false;
                qlRoot.minimizedClients = [];
            }}
            boldSyncTimer.restart();
        }}
        onCountChanged: boldSyncTimer.restart()
    }}

    function toggleShowDesktop() {{
        if (!desktopShown) {{
            var clients = [];
            previouslyActive = tasksModel.activeTask.valid
                ? tasksModel.makePersistentModelIndex(tasksModel.activeTask.row)
                : null;
            for (var i = tasksModel.count - 1; i >= 0; i--) {{
                var idx = tasksModel.makeModelIndex(i);
                var acts = tasksModel.data(idx, TaskManager.AbstractTasksModel.Activities);
                var desks = tasksModel.data(idx, TaskManager.AbstractTasksModel.VirtualDesktops);
                var isHidden = tasksModel.data(idx, TaskManager.AbstractTasksModel.IsHidden);
                var onAct = !acts || acts.length === 0 || acts.indexOf(activityInfo.currentActivity) !== -1;
                var onDesk = !desks || desks.length === 0 || desks[0] === -1 || desks.indexOf(virtualDesktopInfo.currentDesktop) !== -1;
                if (!isHidden && onAct && onDesk) {{
                    tasksModel.requestToggleMinimized(idx);
                    clients.push(tasksModel.makePersistentModelIndex(i));
                }}
            }}
            minimizedClients = clients;
            desktopShown = true;
        }} else {{
            desktopShown = false;
            for (var j = 0; j < minimizedClients.length; j++) {{
                var pidx = minimizedClients[j];
                if (pidx && pidx.valid && tasksModel.data(pidx, TaskManager.AbstractTasksModel.IsHidden)) {{
                    tasksModel.requestToggleMinimized(pidx);
                }}
            }}
            minimizedClients = [];
            if (previouslyActive && previouslyActive.valid) {{
                tasksModel.requestActivate(previouslyActive);
            }}
        }}
    }}

    // Authentic Win2000 bold label on the currently active taskbar button
    function setDescendantLabelsBold(node, isActive, depth) {{
        if (!node || depth > 4) return;
        try {{
            if (node.font !== undefined && node.text !== undefined && String(node.text).length > 0) {{
                if (node.font.bold !== isActive) {{
                    node.font.bold = isActive;
                }}
            }}
            var kids = node.children;
            if (!kids) return;
            for (var i = 0; i < kids.length; i++) {{
                setDescendantLabelsBold(kids[i], isActive, depth + 1);
            }}
        }} catch (e) {{}}
    }}

    function walkTaskFrames(item, depth) {{
        if (!item || depth > 16) return;
        try {{
            if (item.imagePath && String(item.imagePath) === "widgets/tasks") {{
                var pfx = String(item.prefix || "");
                var isActive = (pfx.indexOf("focus") !== -1);
                setDescendantLabelsBold(item, isActive, 0);
                if (item.parent) {{
                    setDescendantLabelsBold(item.parent, isActive, 0);
                }}
                return;
            }}
            var kids = item.children;
            if (!kids) return;
            for (var i = 0; i < kids.length; i++) {{
                walkTaskFrames(kids[i], depth + 1);
            }}
        }} catch (e) {{}}
    }}

    function syncActiveTaskBold() {{
        try {{
            var anc = qlRoot.parent;
            var bestRow = null;
            for (var up = 0; up < 8 && anc; up++) {{
                if (anc.children && anc.children.length >= 4 && anc.width > 400) {{
                    bestRow = anc;
                    break;
                }}
                anc = anc.parent;
            }}
            if (bestRow) {{
                walkTaskFrames(bestRow, 0);
            }}
        }} catch (e) {{}}
    }}

    Timer {{
        id: boldSyncTimer
        interval: 60
        repeat: false
        onTriggered: qlRoot.syncActiveTaskBold()
    }}

    Timer {{
        interval: 1000
        running: true
        repeat: true
        onTriggered: qlRoot.syncActiveTaskBold()
    }}

    Component.onCompleted: boldSyncTimer.restart()

    Kicker.SimpleFavoritesModel {{
        id: quickApps
        favorites: [
            "systemsettings.desktop",
            "org.kde.dolphin.desktop",
            "firefox.desktop",
            "com.mitchellh.ghostty.desktop"
        ]
    }}

    fullRepresentation: RowLayout {{
        spacing: 1
        Layout.fillHeight: true
        Layout.minimumWidth: implicitWidth
        Layout.preferredWidth: implicitWidth
        Layout.maximumWidth: implicitWidth

{_rebar_qml("left")}

        // Classic Win2000 Show Desktop button (always first in Quick Launch!)
        Item {{
            id: showDeskBtn
            Layout.preferredWidth: 24
            Layout.minimumWidth: 24
            Layout.maximumWidth: 24
            Layout.preferredHeight: 24
            Layout.alignment: Qt.AlignVCenter

            Rectangle {{
                anchors.fill: parent
                color: (showDeskMouse.pressed || qlRoot.desktopShown) ? qlRoot.cFacePressed : "transparent"
            }}
            Rectangle {{
                visible: showDeskMouse.containsMouse || showDeskMouse.pressed || qlRoot.desktopShown
                anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right
                height: 1; color: (showDeskMouse.pressed || qlRoot.desktopShown) ? qlRoot.cShadow : qlRoot.cHighlight
            }}
            Rectangle {{
                visible: showDeskMouse.containsMouse || showDeskMouse.pressed || qlRoot.desktopShown
                anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom
                width: 1; color: (showDeskMouse.pressed || qlRoot.desktopShown) ? qlRoot.cShadow : qlRoot.cHighlight
            }}
            Rectangle {{
                visible: showDeskMouse.containsMouse || showDeskMouse.pressed || qlRoot.desktopShown
                anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right
                height: 1; color: (showDeskMouse.pressed || qlRoot.desktopShown) ? qlRoot.cHighlight : qlRoot.cShadow
            }}
            Rectangle {{
                visible: showDeskMouse.containsMouse || showDeskMouse.pressed || qlRoot.desktopShown
                anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom
                width: 1; color: (showDeskMouse.pressed || qlRoot.desktopShown) ? qlRoot.cHighlight : qlRoot.cShadow
            }}

            Kirigami.Icon {{
                width: 16
                height: 16
                anchors.centerIn: parent
                anchors.horizontalCenterOffset: (showDeskMouse.pressed || qlRoot.desktopShown) ? 1 : 0
                anchors.verticalCenterOffset: (showDeskMouse.pressed || qlRoot.desktopShown) ? 1 : 0
                source: "user-desktop"
                animated: false
            }}

            MouseArea {{
                id: showDeskMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: qlRoot.toggleShowDesktop()
            }}
        }}

        Repeater {{
            model: quickApps
            delegate: Item {{
                id: qlBtn
                Layout.preferredWidth: 24
                Layout.minimumWidth: 24
                Layout.maximumWidth: 24
                Layout.preferredHeight: 24
                Layout.alignment: Qt.AlignVCenter

                Rectangle {{
                    anchors.fill: parent
                    color: qlMouse.pressed ? qlRoot.cFacePressed : "transparent"
                }}
                // Classic Win2000 flat toolbar icon -> crisp 1px raised bevel on hover / sunken on press
                Rectangle {{
                    visible: qlMouse.containsMouse || qlMouse.pressed
                    anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right
                    height: 1; color: qlMouse.pressed ? qlRoot.cShadow : qlRoot.cHighlight
                }}
                Rectangle {{
                    visible: qlMouse.containsMouse || qlMouse.pressed
                    anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom
                    width: 1; color: qlMouse.pressed ? qlRoot.cShadow : qlRoot.cHighlight
                }}
                Rectangle {{
                    visible: qlMouse.containsMouse || qlMouse.pressed
                    anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right
                    height: 1; color: qlMouse.pressed ? qlRoot.cHighlight : qlRoot.cShadow
                }}
                Rectangle {{
                    visible: qlMouse.containsMouse || qlMouse.pressed
                    anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom
                    width: 1; color: qlMouse.pressed ? qlRoot.cHighlight : qlRoot.cShadow
                }}

                Kirigami.Icon {{
                    width: 16
                    height: 16
                    anchors.centerIn: parent
                    anchors.horizontalCenterOffset: qlMouse.pressed ? 1 : 0
                    anchors.verticalCenterOffset: qlMouse.pressed ? 1 : 0
                    source: model.decoration
                    animated: false
                }}

                MouseArea {{
                    id: qlMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: quickApps.trigger(index, "", null)
                }}
            }}
        }}

{_rebar_qml("right")}
    }}
}}
"""
    write_text(ql_dir / "contents" / "ui" / "main.qml", ql_qml)
    out_paths.append(ql_dir)

    # -------------------------------------------------------------------------
    # 2. org.plasma2000.traydivider (Authentic Win2000 1px Sunken Tray + Clock Well)
    # -------------------------------------------------------------------------
    td_id = "org.plasma2000.traydivider"
    td_dir = ensure_dir(out_root / "plasma" / "plasmoids" / td_id)
    write_json(
        td_dir / "metadata.json",
        {
            "KPackageStructure": "Plasma/Applet",
            "KPlugin": {
                "Authors": [{"Name": meta["author"]}],
                "Category": "Utilities",
                "Description": "Authentic Windows 2000 sunken 1px notification-area tray well spanning System Tray and Clock",
                "EnabledByDefault": True,
                "Icon": "view-split-left-right",
                "Id": td_id,
                "License": meta["license"],
                "Name": "Plasma2000 Tray Well & Divider",
                "Version": meta["version"],
            },
            "X-Plasma-API-Minimum-Version": "6.0",
        },
    )

    td_qml = f"""import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {{
    id: tdRoot
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property color cShadow: "{c["bevelShadow"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"

    fullRepresentation: Item {{
        id: tdItem
        clip: false
        Layout.preferredWidth: 6
        Layout.minimumWidth: 6
        Layout.maximumWidth: 6
        Layout.fillHeight: true

        property real wellX: 4
        property real wellWidth: 0
        property bool wellActive: wellWidth > 24

        function updateTrayWell() {{
            try {{
                // Walk up until we find the horizontal panel applet row containing our AppletContainer
                var container = tdRoot;
                var row = null;
                var cur = tdRoot.parent;
                for (var up = 0; up < 8 && cur; up++) {{
                    if (cur.children && cur.children.length >= 4 && cur.width > 400) {{
                        row = cur;
                        break;
                    }}
                    container = cur;
                    cur = cur.parent;
                }}
                if (!row || !container) {{
                    wellWidth = 0;
                    return;
                }}

                var myRight = container.x + container.width;
                var minX = 1e9;
                var maxX = -1e9;
                var kids = row.children;
                for (var i = 0; i < kids.length; i++) {{
                    var ch = kids[i];
                    if (!ch || !ch.visible || ch === container || ch.width <= 1) continue;
                    // Only wrap visible panel widgets positioned to our right (System Tray + Digital Clock)
                    if (ch.x >= myRight - 4) {{
                        if (ch.x < minX) minX = ch.x;
                        if (ch.x + ch.width > maxX) maxX = ch.x + ch.width;
                    }}
                }}

                if (maxX > minX + 16) {{
                    var localLeft = tdItem.mapFromItem(row, minX, 0).x;
                    var localRight = tdItem.mapFromItem(row, maxX, 0).x;
                    // Inset cleanly around tray + clock with 2px Win2000 putty margin on all 4 sides
                    wellX = Math.round(localLeft) - 2;
                    wellWidth = Math.round(localRight - localLeft) + 2;
                }} else {{
                    wellWidth = 0;
                }}
            }} catch (e) {{
                wellWidth = 0;
            }}
        }}

        Component.onCompleted: wellTimer.restart()
        onWidthChanged: wellTimer.restart()
        onHeightChanged: wellTimer.restart()

        Timer {{
            id: wellTimer
            interval: 100
            repeat: false
            onTriggered: tdItem.updateTrayWell()
        }}

        // Lightweight periodic refresh so tray icon count or clock width changes stay pixel-locked
        Timer {{
            interval: 800
            running: true
            repeat: true
            onTriggered: tdItem.updateTrayWell()
        }}

        // Fallback: crisp 2px etched vertical separator if placed without tray/clock to its right
        Rectangle {{
            visible: !tdItem.wellActive
            x: 2; y: 1; width: 1; height: Math.max(4, parent.height - 2)
            color: tdRoot.cShadow
        }}
        Rectangle {{
            visible: !tdItem.wellActive
            x: 3; y: 1; width: 1; height: Math.max(4, parent.height - 2)
            color: tdRoot.cHighlight
        }}

        // Iconic Windows 2000 1px sunken inset notification-area well (#808080 TL / #FFFFFF BR)
        // Hollow interior (4 border lines only, enabled: false) so mouse clicks pass cleanly through!
        Item {{
            id: sunkenWell
            visible: tdItem.wellActive
            enabled: false
            z: 99
            x: tdItem.wellX
            y: 3
            width: tdItem.wellWidth
            height: Math.max(16, parent.height - 5)

            // Top sunken shadow (#808080)
            Rectangle {{
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
                height: 1
                color: tdRoot.cShadow
            }}
            // Left sunken shadow (#808080)
            Rectangle {{
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.bottom: parent.bottom
                width: 1
                color: tdRoot.cShadow
            }}
            // Bottom sunken highlight (#FFFFFF)
            Rectangle {{
                anchors.bottom: parent.bottom
                anchors.left: parent.left
                anchors.right: parent.right
                height: 1
                color: tdRoot.cHighlight
            }}
            // Right sunken highlight (#FFFFFF)
            Rectangle {{
                anchors.top: parent.top
                anchors.right: parent.right
                anchors.bottom: parent.bottom
                width: 1
                color: tdRoot.cHighlight
            }}
        }}
    }}
}}
"""
    write_text(td_dir / "contents" / "ui" / "main.qml", td_qml)
    out_paths.append(td_dir)
    return out_paths
