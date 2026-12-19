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
        }}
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

    // Watch Task Manager delegates only when the panel or task list changes.
    // Frame prefixes update the corresponding labels directly on focus changes.
    Instantiator {{
        model: {{
            const targets = [];
            const row = qlRoot.parent?.parent;
            if (!row) return targets;
            for (const box of row.children) {{
                const manager = box.applet;
                if (manager?.plasmoid?.pluginName !== "org.kde.plasma.taskmanager") continue;
                if (!manager.taskList) continue;
                for (const button of manager.taskList.children) {{
                    let frame = null;
                    let label = null;
                    // In QML, "in" reads the property and would make the model
                    // depend on the font that its own delegate updates.
                    for (const part of button.children) {{
                        if (part.imagePath === "widgets/tasks") frame = part;
                        if (part.hasOwnProperty("font") && part.hasOwnProperty("text")) label = part;
                    }}
                    // Preserve the previous last-match behavior. Plasma 6.8 adds a group
                    // overlay with the same SVG and no prefix, leaving the label regular.
                    if (label && frame?.hasOwnProperty("prefix")) targets.push({{label, frame}});
                }}
            }}
            return targets;
        }}
        delegate: Binding {{
            required property var modelData
            target: modelData.label
            property: "font.bold"
            value: String(modelData.frame?.prefix ?? "").includes("focus")
        }}
    }}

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

        // Track the row's children, visibility and geometry through QML bindings.
        // The border is outside the layout, so changing it never resizes the applets.
        readonly property rect well: {{
            const empty = Qt.rect(0, 0, 0, 0);
            let container = tdRoot;
            for (let up = 0; up < 8 && container.parent; ++up) {{
                const row = container.parent;
                if (row.width <= 400 || row.children.length < 4) {{
                    container = row;
                    continue;
                }}

                const myRight = container.x + container.width;
                let minX = Infinity;
                let maxX = -Infinity;
                for (const child of row.children) {{
                    if (child === container || !child.visible || child.x < myRight - 4 || child.width <= 1) continue;
                    minX = Math.min(minX, child.x);
                    maxX = Math.max(maxX, child.x + child.width);
                }}
                if (maxX <= minX + 16) return empty;

                const left = tdItem.mapFromItem(row, minX, 0).x;
                const right = tdItem.mapFromItem(row, maxX, 0).x;
                return Qt.rect(Math.round(left) - 2, 3, Math.round(right - left) + 2, Math.max(16, height - 5));
            }}
            return empty;
        }}
        readonly property bool wellActive: well.width > 24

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
            x: tdItem.well.x
            y: tdItem.well.y
            width: tdItem.well.width
            height: tdItem.well.height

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
