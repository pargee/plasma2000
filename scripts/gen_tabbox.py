"""Generate the authentic Windows 2000 KWin Alt+Tab Window Switcher (kwin/tabbox/plasma2000)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_json, write_text


def generate_tabbox(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    pkg_dir = ensure_dir(out_root / "kwin" / "tabbox" / "plasma2000")

    metadata = {
        "KPackageStructure": "KWin/WindowSwitcher",
        "KPlugin": {
            "Authors": [{"Name": meta["author"]}],
            "Description": "Classic Windows 2000 beveled icon switcher with navy focus box and sunken title bar",
            "Icon": "preferences-system-windows-switcher-big-icons",
            "Id": "plasma2000",
            "License": meta["license"],
            "Name": "Plasma2000 Classic",
            "Version": meta["version"],
        },
        "X-Plasma-API": "declarativeappletscript",
        "X-Plasma-API-Minimum-Version": "6.0",
    }
    write_json(pkg_dir / "metadata.json", metadata)

    qml = f"""import QtQuick
import QtQuick.Layouts
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.kwin as KWin

KWin.TabBoxSwitcher {{
    id: tabBox

    currentIndex: (instantiator.object as Win2000TabBoxDialog)?.currentIndex ?? currentIndex

    Instantiator {{
        id: instantiator
        active: tabBox.visible
        delegate: Win2000TabBoxDialog {{}}
    }}

    component Win2000TabBoxDialog: PlasmaCore.Dialog {{
        property alias currentIndex: icons.currentIndex

        readonly property color cFace: "{c["face"]}"
        readonly property color cHighlight: "{c["bevelHighlight"]}"
        readonly property color cLight: "{c["bevelLight"]}"
        readonly property color cShadow: "{c["bevelShadow"]}"
        readonly property color cDark: "{c["bevelDark"]}"
        readonly property color cNavy: "{c["selectionBg"]}"
        readonly property color cText: "{c["text"]}"

        location: PlasmaCore.Types.Floating
        visible: tabBox.visible
        flags: Qt.ToolTip | Qt.X11BypassWindowManagerHint
        backgroundHints: PlasmaCore.Dialog.NoBackground
        x: Math.round(tabBox.screenGeometry.x + (tabBox.screenGeometry.width - dialogMainItem.width) * 0.5)
        y: Math.round(tabBox.screenGeometry.y + (tabBox.screenGeometry.height - dialogMainItem.height) * 0.5)

        mainItem: Item {{
            id: dialogMainItem

            readonly property int iconSize: 32
            readonly property int cellSize: 44
            readonly property int maxCols: 7
            readonly property int itemCount: Math.max(1, tabBox.model.rowCount())
            readonly property int cols: Math.min(maxCols, Math.max(4, itemCount))
            readonly property int rows: Math.max(1, Math.ceil(itemCount / maxCols))

            width: Math.max(332, cols * cellSize + 32)
            height: rows * cellSize + 60

            // Classic Windows 2000 2px raised outer dialog box (#D4D0C8)
            Rectangle {{
                anchors.fill: parent
                color: cFace
            }}
            // Outer bevel (#ECE9E2 TL / #404040 BR)
            Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: cLight }}
            Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: cLight }}
            Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: cDark }}
            Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: cDark }}
            // Inner bevel (#FFFFFF TL / #808080 BR)
            Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: cHighlight }}
            Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: cHighlight }}
            Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: cShadow }}
            Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: cShadow }}

            ColumnLayout {{
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                anchors.topMargin: 14
                anchors.bottomMargin: 12
                spacing: 10

                GridView {{
                    id: icons
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: Math.min(dialogMainItem.maxCols, Math.max(1, tabBox.model.rowCount())) * dialogMainItem.cellSize
                    Layout.preferredHeight: dialogMainItem.rows * dialogMainItem.cellSize
                    cellWidth: dialogMainItem.cellSize
                    cellHeight: dialogMainItem.cellSize
                    currentIndex: tabBox.currentIndex
                    focus: true
                    flow: GridView.LeftToRight
                    keyNavigationWraps: true
                    interactive: false
                    highlightMoveDuration: 0
                    model: tabBox.model

                    delegate: Item {{
                        property string caption: model.caption
                        width: dialogMainItem.cellSize
                        height: dialogMainItem.cellSize

                        readonly property bool isCurrent: index === icons.currentIndex

                        // Iconic Windows 2000 2px solid #0A246A navy square focus box around active icon
                        Rectangle {{
                            visible: isCurrent
                            anchors.centerIn: parent
                            width: dialogMainItem.iconSize + 10
                            height: dialogMainItem.iconSize + 10
                            color: "transparent"
                            border.width: 2
                            border.color: cNavy
                        }}

                        Kirigami.Icon {{
                            anchors.centerIn: parent
                            width: dialogMainItem.iconSize
                            height: dialogMainItem.iconSize
                            source: model.icon
                            smooth: false
                            animated: false
                            roundToIconSize: true
                        }}

                        MouseArea {{
                            anchors.fill: parent
                            onClicked: {{
                                if (index === icons.currentIndex) {{
                                    icons.model.activate(index);
                                }} else {{
                                    icons.currentIndex = index;
                                }}
                            }}
                            onDoubleClicked: icons.model.activate(index)
                        }}
                    }}
                }}

                // Authentic Windows 2000 sunken 1px etched status well displaying the selected window title
                Item {{
                    Layout.fillWidth: true
                    Layout.preferredHeight: 24

                    Rectangle {{ anchors.fill: parent; color: cFace }}
                    // Sunken 1px bevel (#808080 TL / #FFFFFF BR)
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: cShadow }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: cShadow }}
                    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: cHighlight }}
                    Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: cHighlight }}

                    Text {{
                        anchors.fill: parent
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8
                        text: icons.currentItem ? icons.currentItem.caption : "No open windows"
                        color: cText
                        font.family: "Liberation Sans"
                        font.pixelSize: 12
                        font.bold: false
                        elide: Text.ElideMiddle
                        verticalAlignment: Text.AlignVCenter
                        horizontalAlignment: Text.AlignLeft
                        renderType: Text.NativeRendering
                    }}
                }}
            }}

            Connections {{
                target: tabBox
                function onCurrentIndexChanged() {{
                    icons.currentIndex = tabBox.currentIndex;
                }}
            }}

            Keys.onPressed: event => {{
                if (event.key === Qt.Key_Up) icons.moveCurrentIndexUp();
                else if (event.key === Qt.Key_Down) icons.moveCurrentIndexDown();
                else if (event.key === Qt.Key_Left) icons.moveCurrentIndexLeft();
                else if (event.key === Qt.Key_Right) icons.moveCurrentIndexRight();
            }}
        }}

        onSceneGraphError: () => {{}}
    }}
}}
"""
    write_text(pkg_dir / "contents" / "ui" / "main.qml", qml)
    return pkg_dir
