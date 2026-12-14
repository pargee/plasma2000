"""Generate the authentic Windows 2000 Start Button & Start Menu plasmoid (org.plasma2000.startmenu)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_json, write_text


def generate_startmenu(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    pkg_id = "org.plasma2000.startmenu"
    pkg_dir = ensure_dir(out_root / "plasma" / "plasmoids" / pkg_id)

    metadata = {
        "KPackageStructure": "Plasma/Applet",
        "KPlugin": {
            "Authors": [{"Name": meta["author"]}],
            "Category": "Application Launchers",
            "Description": "Authentic Windows 2000 Start button (raised 3D bevel + rebar divider) and Start menu with vertical side banner",
            "EnabledByDefault": True,
            "Icon": "start-here-kde",
            "Id": pkg_id,
            "License": meta["license"],
            "Name": "Plasma2000 Start Menu",
            "Version": meta["version"],
        },
        "X-Plasma-API-Minimum-Version": "6.0",
        "X-Plasma-Provides": [
            "org.kde.plasma.launchermenu",
        ],
    }
    write_json(pkg_dir / "metadata.json", metadata)

    main_qml = f"""import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.private.kicker as Kicker
import org.kde.kirigami as Kirigami

PlasmoidItem {{
    id: root

    // Design tokens from Plasma2000
    readonly property color cFace: "{c["face"]}"
    readonly property color cFaceHover: "{c["faceHover"]}"
    readonly property color cFacePressed: "{c["facePressed"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"
    readonly property color cLight: "{c["bevelLight"]}"
    readonly property color cShadow: "{c["bevelShadow"]}"
    readonly property color cDark: "{c["bevelDark"]}"
    readonly property color cNavy: "{c["selectionBg"]}"
    readonly property color cSky: "{c["titleActiveEnd"]}"
    readonly property color cSlate: "{c["desktopBlue"]}"
    readonly property color cViewBg: "{c["viewBg"]}"
    readonly property color cText: "{c["text"]}"
    readonly property color cTextMuted: "{c["textMuted"]}"
    readonly property color cSelText: "{c["selectionText"]}"

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    switchWidth: 0
    switchHeight: 0
    preferredRepresentation: compactRepresentation

    Kicker.RootModel {{
        id: rootModel
        autoPopulate: true
        appNameFormat: 0
        flat: false
        sorted: true
        showSeparators: false
        appletInterface: root
        showAllApps: true
        showAllAppsCategorized: false
        showTopLevelItems: false
        showRecentApps: true
        showRecentDocs: false
        showPowerSession: false
    }}

    Kicker.RunnerModel {{
        id: runnerModel
        appletInterface: root
        mergeResults: true
    }}

    Kicker.SimpleFavoritesModel {{
        id: quickShortcuts
        favorites: [
            "systemsettings.desktop",
            "org.kde.dolphin.desktop",
            "com.mitchellh.ghostty.desktop"
        ]
    }}

    Kicker.SystemModel {{
        id: systemModel
    }}

    function closeMenu() {{
        root.expanded = false
    }}

    // =========================================================================
    // CompactRepresentation: Pixel-Accurate Windows 2000 Start Button
    // Compact proportions, waving 4-color flag, bold "Start", true 1px dotted
    // focus rectangle when open. (Taskbar rebar dividers live in Quick Launch.)
    // =========================================================================
    compactRepresentation: Item {{
        id: startBtnBox
        Layout.fillHeight: true
        Layout.minimumWidth: startBtnRow.implicitWidth + 10
        Layout.preferredWidth: startBtnRow.implicitWidth + 10
        Layout.maximumWidth: startBtnRow.implicitWidth + 12

        readonly property bool isDown: root.expanded || startMouse.pressed

        Item {{
            id: startBtn
            anchors.fill: parent
            anchors.topMargin: 1
            anchors.bottomMargin: 1
            anchors.leftMargin: 0
            anchors.rightMargin: 0

            // Base face (#D4D0C8 — stays clean putty even when sunken, like real Win2000!)
            Rectangle {{
                anchors.fill: parent
                color: startMouse.pressed ? root.cFacePressed : (startMouse.containsMouse && !root.expanded ? root.cFaceHover : root.cFace)
            }}

            // Outer 1px bevel (raised: #FFFFFF TL / #404040 BR; sunken: #404040 TL / #FFFFFF BR)
            Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: startBtnBox.isDown ? root.cDark : root.cHighlight }}
            Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: startBtnBox.isDown ? root.cDark : root.cHighlight }}
            Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: startBtnBox.isDown ? root.cHighlight : root.cDark }}
            Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: startBtnBox.isDown ? root.cHighlight : root.cDark }}

            // Inner 1px bevel (raised: #ECE9E2 TL / #808080 BR; sunken: #808080 TL / #D4D0C8 BR)
            Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: startBtnBox.isDown ? root.cShadow : root.cLight }}
            Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: startBtnBox.isDown ? root.cShadow : root.cLight }}
            Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: startBtnBox.isDown ? root.cFace : root.cShadow }}
            Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: startBtnBox.isDown ? root.cFace : root.cShadow }}

            // True 1px alternating-pixel Win2000 dotted focus rectangle when Start menu is open!
            Canvas {{
                id: dottedFocus
                visible: root.expanded
                anchors.fill: parent
                anchors.margins: 3
                onVisibleChanged: if (visible) requestPaint()
                onWidthChanged: if (visible) requestPaint()
                onHeightChanged: if (visible) requestPaint()
                onPaint: {{
                    var ctx = getContext("2d")
                    ctx.clearRect(0, 0, width, height)
                    ctx.fillStyle = "#000000"
                    var w = Math.floor(width)
                    var h = Math.floor(height)
                    for (var x = 0; x < w; x += 2) {{
                        ctx.fillRect(x, 0, 1, 1)
                        ctx.fillRect(x, h - 1, 1, 1)
                    }}
                    for (var y = 0; y < h; y += 2) {{
                        ctx.fillRect(0, y, 1, 1)
                        ctx.fillRect(w - 1, y, 1, 1)
                    }}
                }}
            }}

            RowLayout {{
                id: startBtnRow
                anchors.centerIn: parent
                anchors.horizontalCenterOffset: startBtnBox.isDown ? 1 : 0
                anchors.verticalCenterOffset: startBtnBox.isDown ? 1 : 0
                spacing: 3

                Kirigami.Icon {{
                    Layout.preferredWidth: 22
                    Layout.preferredHeight: 22
                    Layout.alignment: Qt.AlignVCenter
                    source: "start-here-kde"
                    roundToIconSize: false
                    animated: false
                }}

                Text {{
                    text: "Start"
                    color: root.cText
                    font.family: "Liberation Sans"
                    font.pixelSize: 13
                    font.bold: true
                    renderType: Text.NativeRendering
                    Layout.alignment: Qt.AlignVCenter
                }}
            }}

            MouseArea {{
                id: startMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: root.expanded = !root.expanded
            }}
        }}
    }}

    // =========================================================================
    // FullRepresentation: Authentic Windows 2000 Start Menu with Side Banner
    // Left vertical banner ("Plasma 2000") + Categories + Quick Shortcuts + Apps Submenu
    // =========================================================================
    fullRepresentation: Item {{
        id: menuRoot
        Layout.minimumWidth: 530
        Layout.preferredWidth: 550
        Layout.minimumHeight: 470
        Layout.preferredHeight: 500

        property int activeCategoryIndex: 0
        property var activeSubModel: null
        property string activeCategoryTitle: ""
        property bool searching: searchField.text.trim().length > 0

        function isSeparatorRow(idx) {{
            if (idx < 0 || idx >= rootModel.count) return true
            var idxObj = rootModel.index(idx, 0)
            var lbl = rootModel.data(idxObj, Qt.DisplayRole)
            return !lbl || String(lbl).trim().length === 0
        }}

        function selectCategory(idx) {{
            if (idx < 0 || idx >= rootModel.count) return
            if (isSeparatorRow(idx)) return
            activeCategoryIndex = idx
            var m = rootModel.modelForRow(idx)
            activeSubModel = m
            var idxObj = rootModel.index(idx, 0)
            activeCategoryTitle = rootModel.data(idxObj, Qt.DisplayRole) || "Programs"
        }}

        function nextCategory(step) {{
            if (rootModel.count <= 0) return
            var idx = activeCategoryIndex
            for (var tries = 0; tries < rootModel.count; tries++) {{
                idx = (idx + step + rootModel.count) % rootModel.count
                if (!isSeparatorRow(idx)) {{
                    selectCategory(idx)
                    catList.positionViewAtIndex(idx, ListView.Contain)
                    return
                }}
            }}
        }}

        function firstValidCategory() {{
            for (var i = 0; i < rootModel.count; i++) {{
                if (!isSeparatorRow(i)) return i
            }}
            return 0
        }}

        function launchSearchResult(idx) {{
            if (!menuRoot.searching) return false
            var m = searchList.model || (runnerModel.count > 0 ? runnerModel.modelForRow(0) : null)
            if (!m || m.count <= 0) return false
            var target = (idx >= 0 && idx < m.count) ? idx : 0
            m.trigger(target, "", null)
            root.closeMenu()
            return true
        }}

        function moveSearchSelection(step) {{
            if (searchList.count <= 0) return
            var cur = searchList.currentIndex
            if (cur < 0 || cur >= searchList.count) {{
                searchList.currentIndex = step > 0 ? 0 : (searchList.count - 1)
            }} else {{
                searchList.currentIndex = (cur + step + searchList.count) % searchList.count
            }}
            searchList.positionViewAtIndex(searchList.currentIndex, ListView.Contain)
        }}

        Component.onCompleted: {{
            if (rootModel.count > 0) {{
                selectCategory(firstValidCategory())
            }}
        }}

        Connections {{
            target: root
            function onExpandedChanged() {{
                if (root.expanded) {{
                    searchField.text = ""
                    runnerModel.query = ""
                    searchList.currentIndex = 0
                    if (rootModel.count > 0 && (menuRoot.activeSubModel === null || menuRoot.activeCategoryIndex >= rootModel.count || menuRoot.isSeparatorRow(menuRoot.activeCategoryIndex))) {{
                        menuRoot.selectCategory(menuRoot.firstValidCategory())
                    }}
                    searchField.forceActiveFocus()
                    Qt.callLater(function() {{
                        if (root.expanded) {{
                            searchField.forceActiveFocus()
                        }}
                    }})
                }}
            }}
        }}

        Connections {{
            target: rootModel
            function onCountChanged() {{
                if (rootModel.count > 0 && menuRoot.activeSubModel === null) {{
                    menuRoot.selectCategory(menuRoot.firstValidCategory())
                }}
            }}
        }}

        Rectangle {{
            anchors.fill: parent
            color: root.cFace
        }}

        RowLayout {{
            anchors.fill: parent
            anchors.margins: 2
            spacing: 0

            // Iconic Windows 2000 Vertical Side Banner (26px wide, unclipped!)
            Rectangle {{
                id: sideBanner
                Layout.fillWidth: false
                Layout.minimumWidth: 26
                Layout.preferredWidth: 26
                Layout.maximumWidth: 26
                Layout.fillHeight: true
                clip: true
                gradient: Gradient {{
                    GradientStop {{ position: 0.0; color: "#000000" }}
                    GradientStop {{ position: 0.35; color: root.cNavy }}
                    GradientStop {{ position: 1.0; color: root.cSlate }}
                }}

                Row {{
                    spacing: 5
                    x: 4
                    y: sideBanner.height - 12
                    transformOrigin: Item.TopLeft
                    rotation: -90

                    Text {{
                        text: "Plasma"
                        color: "#D4D0C8"
                        font.family: "Liberation Sans"
                        font.pixelSize: 15
                        font.bold: true
                        renderType: Text.NativeRendering
                    }}
                    Text {{
                        text: "2000"
                        color: "#FFFFFF"
                        font.family: "Liberation Sans"
                        font.pixelSize: 15
                        font.bold: false
                        renderType: Text.NativeRendering
                    }}
                }}
            }}

            ColumnLayout {{
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 0

                // Top Quick-Search Bar (sunken 2px white Win2000 text field + clear button)
                Rectangle {{
                    Layout.fillWidth: true
                    Layout.preferredHeight: 34
                    color: root.cFace

                    Item {{
                        anchors.fill: parent
                        anchors.margins: 4

                        Rectangle {{ anchors.fill: parent; color: root.cViewBg }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: root.cShadow }}
                        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: root.cDark }}
                        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: root.cDark }}
                        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: root.cHighlight }}

                        RowLayout {{
                            anchors.fill: parent
                            anchors.leftMargin: 6
                            anchors.rightMargin: 4
                            spacing: 5

                            Kirigami.Icon {{
                                Layout.preferredWidth: 14
                                Layout.preferredHeight: 14
                                source: "edit-find"
                                animated: false
                            }}

                            TextInput {{
                                id: searchField
                                Layout.fillWidth: true
                                color: root.cText
                                selectionColor: root.cNavy
                                selectedTextColor: root.cSelText
                                font.family: "Liberation Sans"
                                font.pixelSize: 12
                                clip: true
                                renderType: Text.NativeRendering

                                onTextChanged: {{
                                    runnerModel.query = text.trim()
                                    searchList.currentIndex = 0
                                }}

                                onAccepted: {{
                                    menuRoot.launchSearchResult(searchList.currentIndex)
                                }}

                                Keys.onEscapePressed: {{
                                    if (text.length > 0) {{
                                        text = ""
                                    }} else {{
                                        root.closeMenu()
                                    }}
                                }}
                                Keys.onDownPressed: {{
                                    if (menuRoot.searching) {{
                                        menuRoot.moveSearchSelection(1)
                                    }} else if (catList.count > 0) {{
                                        catList.forceActiveFocus()
                                        menuRoot.nextCategory(1)
                                    }}
                                }}
                                Keys.onUpPressed: {{
                                    if (menuRoot.searching) {{
                                        menuRoot.moveSearchSelection(-1)
                                    }} else if (catList.count > 0) {{
                                        catList.forceActiveFocus()
                                        menuRoot.nextCategory(-1)
                                    }}
                                }}

                                Text {{
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: "Search programs and files..."
                                    color: root.cTextMuted
                                    visible: !searchField.text
                                    font.family: "Liberation Sans"
                                    font.pixelSize: 12
                                    renderType: Text.NativeRendering
                                }}
                            }}

                            // Crisp Win2000 mini clear [x] button when searching
                            Rectangle {{
                                visible: searchField.text.length > 0
                                Layout.preferredWidth: 16
                                Layout.preferredHeight: 16
                                color: clrMouse.pressed ? root.cFacePressed : root.cFace
                                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: clrMouse.pressed ? root.cDark : root.cHighlight }}
                                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: clrMouse.pressed ? root.cDark : root.cHighlight }}
                                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: clrMouse.pressed ? root.cHighlight : root.cDark }}
                                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: clrMouse.pressed ? root.cHighlight : root.cDark }}
                                Text {{
                                    anchors.centerIn: parent
                                    text: "×"
                                    color: root.cText
                                    font.family: "Liberation Sans"
                                    font.pixelSize: 12
                                    font.bold: true
                                    renderType: Text.NativeRendering
                                }}
                                MouseArea {{
                                    id: clrMouse
                                    anchors.fill: parent
                                    onClicked: {{
                                        searchField.text = ""
                                        searchField.forceActiveFocus()
                                    }}
                                }}
                            }}
                        }}
                    }}

                    Rectangle {{ anchors.bottom: parent.bottom; anchors.bottomMargin: 1; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                }}

                // Center Content: Two-Column Categories + Direct Shortcuts + Cascading Apps Submenu
                Item {{
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    RowLayout {{
                        anchors.fill: parent
                        spacing: 0
                        visible: !menuRoot.searching

                        // Left Column: Program Categories + Direct Win2000 System Shortcuts
                        ColumnLayout {{
                            Layout.fillWidth: false
                            Layout.minimumWidth: 200
                            Layout.preferredWidth: 206
                            Layout.maximumWidth: 212
                            Layout.fillHeight: true
                            spacing: 0

                            ListView {{
                                id: catList
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                clip: true
                                model: rootModel
                                currentIndex: menuRoot.activeCategoryIndex
                                boundsBehavior: Flickable.StopAtBounds
                                keyNavigationWraps: true

                                Keys.onEscapePressed: root.closeMenu()
                                Keys.onDownPressed: menuRoot.nextCategory(1)
                                Keys.onUpPressed: menuRoot.nextCategory(-1)
                                Keys.onRightPressed: {{
                                    if (appList.count > 0) {{
                                        appList.currentIndex = 0
                                        appList.forceActiveFocus()
                                    }}
                                }}
                                Keys.onReturnPressed: {{
                                    if (appList.count > 0) {{
                                        appList.currentIndex = 0
                                        appList.forceActiveFocus()
                                    }}
                                }}
                                Keys.onEnterPressed: {{
                                    if (appList.count > 0) {{
                                        appList.currentIndex = 0
                                        appList.forceActiveFocus()
                                    }}
                                }}

                                delegate: Item {{
                                    id: catRow
                                    width: catList.width
                                    readonly property bool isSep: !model.display || String(model.display).trim().length === 0
                                    height: isSep ? 8 : 27
                                    readonly property bool isActive: !isSep && ((index === menuRoot.activeCategoryIndex) || catMouse.containsMouse)

                                    Item {{
                                        visible: catRow.isSep
                                        anchors.fill: parent
                                        Rectangle {{ anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: -1; anchors.left: parent.left; anchors.right: parent.right; anchors.leftMargin: 6; anchors.rightMargin: 6; height: 1; color: root.cShadow }}
                                        Rectangle {{ anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: 0; anchors.left: parent.left; anchors.right: parent.right; anchors.leftMargin: 6; anchors.rightMargin: 6; height: 1; color: root.cHighlight }}
                                    }}

                                    Rectangle {{
                                        visible: !catRow.isSep
                                        anchors.fill: parent
                                        color: catRow.isActive ? root.cNavy : "transparent"

                                        RowLayout {{
                                            anchors.fill: parent
                                            anchors.leftMargin: 8
                                            anchors.rightMargin: 8
                                            spacing: 8

                                            Kirigami.Icon {{
                                                Layout.preferredWidth: 18
                                                Layout.preferredHeight: 18
                                                source: (model.display === "Recent Applications" || model.display === "All Applications") ? "folder-open" : model.decoration
                                                animated: false
                                            }}

                                            Text {{
                                                Layout.fillWidth: true
                                                text: model.display || ""
                                                color: catRow.isActive ? root.cSelText : root.cText
                                                font.family: "Liberation Sans"
                                                font.pixelSize: 12
                                                elide: Text.ElideRight
                                                renderType: Text.NativeRendering
                                            }}

                                            Text {{
                                                text: "▸"
                                                color: catRow.isActive ? root.cSelText : root.cText
                                                font.family: "Liberation Sans"
                                                font.pixelSize: 11
                                                renderType: Text.NativeRendering
                                            }}
                                        }}

                                        MouseArea {{
                                            id: catMouse
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            onEntered: menuRoot.selectCategory(index)
                                            onClicked: menuRoot.selectCategory(index)
                                        }}
                                    }}
                                }}
                            }}

                            // Etched separator above one-click Win2000 shortcuts (Control Panel, Files, Terminal)
                            Item {{
                                Layout.fillWidth: true
                                Layout.preferredHeight: 6
                                Rectangle {{ anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: -1; anchors.left: parent.left; anchors.right: parent.right; anchors.leftMargin: 6; anchors.rightMargin: 6; height: 1; color: root.cShadow }}
                                Rectangle {{ anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: 0; anchors.left: parent.left; anchors.right: parent.right; anchors.leftMargin: 6; anchors.rightMargin: 6; height: 1; color: root.cHighlight }}
                            }}

                            Repeater {{
                                model: quickShortcuts
                                delegate: Rectangle {{
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 27
                                    color: qsMouse.containsMouse ? root.cNavy : "transparent"

                                    RowLayout {{
                                        anchors.fill: parent
                                        anchors.leftMargin: 8
                                        anchors.rightMargin: 8
                                        spacing: 8

                                        Kirigami.Icon {{
                                            Layout.preferredWidth: 18
                                            Layout.preferredHeight: 18
                                            source: model.decoration
                                            animated: false
                                        }}
                                        Text {{
                                            Layout.fillWidth: true
                                            text: (model.display === "System Settings") ? "Control Panel" : model.display
                                            color: qsMouse.containsMouse ? root.cSelText : root.cText
                                            font.family: "Liberation Sans"
                                            font.pixelSize: 12
                                            elide: Text.ElideRight
                                            renderType: Text.NativeRendering
                                        }}
                                    }}

                                    MouseArea {{
                                        id: qsMouse
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: {{
                                            quickShortcuts.trigger(index, "", null)
                                            root.closeMenu()
                                        }}
                                    }}
                                }}
                            }}
                        }}

                        // Etched 2px vertical divider between Categories & Submenu pane
                        Rectangle {{ Layout.fillWidth: false; Layout.preferredWidth: 1; Layout.fillHeight: true; color: root.cShadow }}
                        Rectangle {{ Layout.fillWidth: false; Layout.preferredWidth: 1; Layout.fillHeight: true; color: root.cHighlight }}

                        // Right Column: Active Category Submenu (Apps List)
                        ColumnLayout {{
                            Layout.fillWidth: true
                            Layout.minimumWidth: 260
                            Layout.fillHeight: true
                            spacing: 0

                            Rectangle {{
                                Layout.fillWidth: true
                                height: 24
                                color: root.cFace
                                Text {{
                                    anchors.verticalCenter: parent.verticalCenter
                                    anchors.left: parent.left
                                    anchors.leftMargin: 8
                                    text: menuRoot.activeCategoryTitle
                                    color: root.cTextMuted
                                    font.family: "Liberation Sans"
                                    font.pixelSize: 11
                                    font.bold: true
                                    renderType: Text.NativeRendering
                                }}
                                Rectangle {{ anchors.bottom: parent.bottom; anchors.bottomMargin: 1; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                            }}

                            ListView {{
                                id: appList
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                clip: true
                                model: menuRoot.activeSubModel
                                boundsBehavior: Flickable.StopAtBounds
                                currentIndex: -1

                                Keys.onEscapePressed: root.closeMenu()
                                Keys.onLeftPressed: {{
                                    appList.currentIndex = -1
                                    catList.forceActiveFocus()
                                }}
                                Keys.onDownPressed: {{
                                    if (count > 0) {{
                                        currentIndex = (currentIndex + 1) % count
                                        positionViewAtIndex(currentIndex, ListView.Contain)
                                    }}
                                }}
                                Keys.onUpPressed: {{
                                    if (count > 0) {{
                                        currentIndex = (currentIndex - 1 + count) % count
                                        positionViewAtIndex(currentIndex, ListView.Contain)
                                    }}
                                }}
                                function launchCurrentApp() {{
                                    if (menuRoot.activeSubModel && currentIndex >= 0) {{
                                        menuRoot.activeSubModel.trigger(currentIndex, "", null)
                                        root.closeMenu()
                                    }}
                                }}
                                Keys.onReturnPressed: launchCurrentApp()
                                Keys.onEnterPressed: launchCurrentApp()

                                QQC2.ScrollBar.vertical: QQC2.ScrollBar {{
                                    policy: QQC2.ScrollBar.AsNeeded
                                }}

                                delegate: Rectangle {{
                                    id: appRow
                                    width: appList.width
                                    height: 28
                                    readonly property bool isHi: appMouse.containsMouse || (appList.activeFocus && ListView.isCurrentItem)
                                    color: isHi ? root.cNavy : "transparent"

                                    RowLayout {{
                                        anchors.fill: parent
                                        anchors.leftMargin: 8
                                        anchors.rightMargin: 8
                                        spacing: 8

                                        Kirigami.Icon {{
                                            Layout.preferredWidth: 18
                                            Layout.preferredHeight: 18
                                            source: model.decoration
                                            animated: false
                                        }}

                                        Text {{
                                            Layout.fillWidth: true
                                            text: model.display
                                            color: appRow.isHi ? root.cSelText : root.cText
                                            font.family: "Liberation Sans"
                                            font.pixelSize: 12
                                            elide: Text.ElideRight
                                            renderType: Text.NativeRendering
                                        }}
                                    }}

                                    MouseArea {{
                                        id: appMouse
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        onClicked: {{
                                            if (menuRoot.activeSubModel) {{
                                                menuRoot.activeSubModel.trigger(index, "", null)
                                            }}
                                            root.closeMenu()
                                        }}
                                    }}
                                }}
                            }}
                        }}
                    }}

                    // Live Search Results
                    ListView {{
                        id: searchList
                        anchors.fill: parent
                        visible: menuRoot.searching
                        clip: true
                        model: runnerModel.count > 0 ? runnerModel.modelForRow(0) : null
                        boundsBehavior: Flickable.StopAtBounds
                        keyNavigationWraps: true
                        currentIndex: 0

                        onCountChanged: {{
                            if (count > 0 && (currentIndex < 0 || currentIndex >= count)) {{
                                currentIndex = 0
                            }}
                        }}

                        Keys.onEscapePressed: {{
                            if (searchField.text.length > 0) {{
                                searchField.text = ""
                                searchField.forceActiveFocus()
                            }} else {{
                                root.closeMenu()
                            }}
                        }}
                        Keys.onDownPressed: menuRoot.moveSearchSelection(1)
                        Keys.onUpPressed: menuRoot.moveSearchSelection(-1)
                        Keys.onReturnPressed: menuRoot.launchSearchResult(searchList.currentIndex)
                        Keys.onEnterPressed: menuRoot.launchSearchResult(searchList.currentIndex)

                        QQC2.ScrollBar.vertical: QQC2.ScrollBar {{
                            policy: QQC2.ScrollBar.AsNeeded
                        }}

                        delegate: Rectangle {{
                            id: srRow
                            width: searchList.width
                            height: 30
                            readonly property bool isHi: srMouse.containsMouse || ((searchField.activeFocus || searchList.activeFocus) && ListView.isCurrentItem)
                            color: isHi ? root.cNavy : "transparent"

                            RowLayout {{
                                anchors.fill: parent
                                anchors.leftMargin: 8
                                anchors.rightMargin: 8
                                spacing: 8

                                Kirigami.Icon {{
                                    Layout.preferredWidth: 20
                                    Layout.preferredHeight: 20
                                    source: model.decoration
                                    animated: false
                                }}
                                Text {{
                                    Layout.fillWidth: true
                                    text: model.display
                                    color: srRow.isHi ? root.cSelText : root.cText
                                    font.family: "Liberation Sans"
                                    font.pixelSize: 12
                                    elide: Text.ElideRight
                                    renderType: Text.NativeRendering
                                }}
                            }}

                            MouseArea {{
                                id: srMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                onClicked: menuRoot.launchSearchResult(index)
                            }}
                        }}
                    }}
                }}

                // Bottom Power / Session Bar with distinct Win2000 icons (Lock, Log Out, Sleep, Restart, Shut Down)
                Rectangle {{ Layout.fillWidth: true; height: 1; color: root.cShadow }}
                Rectangle {{ Layout.fillWidth: true; height: 1; color: root.cHighlight }}
                Rectangle {{
                    Layout.fillWidth: true
                    Layout.preferredHeight: 34
                    color: root.cFace

                    RowLayout {{
                        anchors.fill: parent
                        anchors.leftMargin: 6
                        anchors.rightMargin: 6
                        spacing: 4

                        Item {{ Layout.fillWidth: true }}

                        Repeater {{
                            model: systemModel
                            delegate: Rectangle {{
                                id: pwrBtn
                                visible: model.display === "Lock" || model.display === "Log Out" || model.display === "Sleep" || model.display === "Restart" || model.display === "Shut Down"
                                Layout.preferredHeight: 24
                                Layout.preferredWidth: pwrRow.implicitWidth + 12
                                color: pwrMouse.pressed ? root.cFacePressed : (pwrMouse.containsMouse ? root.cFaceHover : root.cFace)

                                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: pwrMouse.pressed ? root.cDark : root.cHighlight }}
                                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: pwrMouse.pressed ? root.cDark : root.cHighlight }}
                                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: pwrMouse.pressed ? root.cHighlight : root.cDark }}
                                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: pwrMouse.pressed ? root.cHighlight : root.cDark }}
                                Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: pwrMouse.pressed ? root.cShadow : root.cLight }}
                                Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: pwrMouse.pressed ? root.cShadow : root.cLight }}
                                Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: pwrMouse.pressed ? root.cLight : root.cShadow }}
                                Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: pwrMouse.pressed ? root.cLight : root.cShadow }}

                                RowLayout {{
                                    id: pwrRow
                                    anchors.centerIn: parent
                                    anchors.horizontalCenterOffset: pwrMouse.pressed ? 1 : 0
                                    anchors.verticalCenterOffset: pwrMouse.pressed ? 1 : 0
                                    spacing: 4
                                    Kirigami.Icon {{
                                        Layout.preferredWidth: 16
                                        Layout.preferredHeight: 16
                                        source: {{
                                            if (model.display === "Lock") return "system-lock-screen"
                                            if (model.display === "Log Out") return "system-log-out"
                                            if (model.display === "Sleep") return "system-suspend"
                                            if (model.display === "Restart") return "system-reboot"
                                            if (model.display === "Shut Down") return "system-shutdown"
                                            return model.decoration
                                        }}
                                        animated: false
                                    }}
                                    Text {{
                                        text: model.display
                                        color: root.cText
                                        font.family: "Liberation Sans"
                                        font.pixelSize: 11
                                        renderType: Text.NativeRendering
                                    }}
                                }}

                                MouseArea {{
                                    id: pwrMouse
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    onClicked: {{
                                        systemModel.trigger(index, "", null)
                                        root.closeMenu()
                                    }}
                                }}
                            }}
                        }}
                    }}
                }}
            }}
        }}
    }}
}}
"""
    write_text(pkg_dir / "contents" / "ui" / "main.qml", main_qml)
    return pkg_dir
