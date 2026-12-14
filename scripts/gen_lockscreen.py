"""Generate the authentic Windows 2000 Professional "Unlock Computer" KDE Lock Screen
inside the Plasma2000 Look & Feel package (contents/lockscreen/LockScreen.qml).
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, find_real_start_emblem, write_text


def generate_lockscreen(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    lnf_id = meta["lookAndFeelId"]
    ls_dir = ensure_dir(out_root / "plasma" / "look-and-feel" / lnf_id / "contents" / "lockscreen")

    emblem_src = find_real_start_emblem(48)
    has_emblem = emblem_src is not None
    if emblem_src is not None:
        shutil.copy2(emblem_src, ls_dir / "emblem.png")

    emblem_qml = (
        """                Image {
                    width: 48; height: 48
                    source: Qt.resolvedUrl("emblem.png")
                    sourceSize: Qt.size(48, 48)
                    fillMode: Image.PreserveAspectFit
                    smooth: false
                    anchors.verticalCenter: parent.verticalCenter
                }"""
        if has_emblem
        else """                Canvas {
                    width: 48
                    height: 40
                    anchors.verticalCenter: parent.verticalCenter
                    onPaint: {
                        var ctx = getContext("2d");
                        ctx.clearRect(0, 0, width, height);
                        var trail = [
                            [1, 9, "#000000"], [6, 9, "#000000"], [11, 8, "#000000"],
                            [1, 15, "#E52B1E"], [6, 15, "#E52B1E"], [11, 14, "#E52B1E"],
                            [1, 22, "#1C74E4"], [6, 22, "#1C74E4"], [11, 21, "#1C74E4"],
                            [1, 28, "#000000"], [6, 28, "#000000"], [11, 27, "#000000"],
                        ];
                        for (var i = 0; i < trail.length; i++) {
                            ctx.fillStyle = trail[i][2];
                            ctx.fillRect(trail[i][0], trail[i][1], 4, 4);
                        }
                        ctx.fillStyle = "#000000";
                        ctx.fillRect(17, 4, 29, 31);
                        ctx.fillStyle = "#FF1818"; ctx.fillRect(20, 7, 10, 11);
                        ctx.fillStyle = "#00D400"; ctx.fillRect(33, 6, 10, 11);
                        ctx.fillStyle = "#0058FF"; ctx.fillRect(20, 21, 10, 11);
                        ctx.fillStyle = "#FFE000"; ctx.fillRect(33, 20, 10, 11);
                    }
                }"""
    )

    lockscreen_qml = f"""import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator
import org.kde.plasma.private.sessions

Rectangle {{
    id: root
    color: "{c["desktopBlue"]}"

    // Magical properties expected by kscreenlocker_greet
    property bool debug: false
    property bool viewVisible: true
    property string notification: ""
    property string pendingPassword: ""
    property bool unlocking: false

    signal clearPassword()
    signal notificationRepeated()

    implicitWidth: 1280
    implicitHeight: 720

    readonly property color cFace: "{c["face"]}"
    readonly property color cFaceHover: "{c["faceHover"]}"
    readonly property color cFacePressed: "{c["facePressed"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"
    readonly property color cLight: "{c["bevelLight"]}"
    readonly property color cShadow: "{c["bevelShadow"]}"
    readonly property color cDark: "{c["bevelDark"]}"
    readonly property color cNavy: "{c["selectionBg"]}"
    readonly property color cTitleEnd: "{c["titleActiveEnd"]}"
    readonly property color cViewBg: "{c["viewBg"]}"
    readonly property color cText: "{c["text"]}"

    SessionManagement {{ id: sessionManagement }}

    KeyboardIndicator.KeyState {{
        id: capsLockState
        key: Qt.Key_CapsLock
    }}

    function submitPassword() {{
        if (root.unlocking) return;
        root.notification = "";
        var pwd = passwordField.text;
        if (typeof authenticator === "undefined" || !authenticator) {{
            root.notification = "Preview mode: enter password to test.";
            return;
        }}
        if (authenticator.pamTimeout) {{
            root.pendingPassword = pwd;
            root.unlocking = true;
        }} else {{
            root.unlocking = true;
            authenticator.respond(pwd);
        }}
    }}

    Connections {{
        target: (typeof authenticator !== "undefined") ? authenticator : null
        ignoreUnknownSignals: true

        function onFailed(kind) {{
            if (kind !== undefined && kind !== 0) return;
            root.unlocking = false;
            root.pendingPassword = "";
            root.notification = "The system could not unlock the computer. Make sure your password is correct.";
            passwordField.text = "";
            passwordField.forceActiveFocus();
            authenticator.startAuthenticating();
        }}

        function onSucceeded() {{
            authenticator.stopAuthenticating();
            Qt.quit();
        }}

        function onPamTimeoutChanged() {{
            if (!authenticator.pamTimeout && root.pendingPassword.length > 0) {{
                var pwd = root.pendingPassword;
                root.pendingPassword = "";
                authenticator.respond(pwd);
            }}
        }}

        function onErrorMessageChanged() {{
            if (authenticator.errorMessage) {{
                root.notification = authenticator.errorMessage;
                root.unlocking = false;
            }}
        }}

        function onInfoMessageChanged() {{
            if (authenticator.infoMessage) {{
                root.notification = authenticator.infoMessage;
            }}
        }}

        function onPromptForSecretChanged() {{
            root.unlocking = false;
            passwordField.forceActiveFocus();
        }}
    }}

    Connections {{
        target: sessionManagement
        function onAboutToSuspend() {{
            passwordField.text = "";
            root.notification = "";
            root.unlocking = false;
        }}
    }}

    Timer {{
        interval: 1000
        running: (typeof authenticator !== "undefined") && authenticator && !authenticator.unlocked
        repeat: true
        onTriggered: authenticator.startAuthenticating()
    }}

    Component.onCompleted: {{
        if (typeof authenticator !== "undefined" && authenticator) {{
            authenticator.startAuthenticating();
        }}
        passwordField.forceActiveFocus();
    }}

    // Multi-monitor pointer activation so typing always targets the active monitor
    HoverHandler {{
        onHoveredChanged: {{
            if (hovered && root.Window.window) {{
                root.Window.window.requestActivate();
                passwordField.forceActiveFocus();
            }}
        }}
    }}

    // Click anywhere to refocus password field
    MouseArea {{
        anchors.fill: parent
        onPressed: passwordField.forceActiveFocus()
    }}

    // Subtle classic clock in bottom-right corner (matches SDDM Main.qml)
    Text {{
        id: cornerClock
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.rightMargin: 18
        anchors.bottomMargin: 14
        color: "#D6E6F7"
        font.family: "Liberation Sans"
        font.pixelSize: Math.round(13 * dlg.uiScale)
        text: Qt.formatDateTime(new Date(), "ddd MMM d, h:mm AP")
        Timer {{
            interval: 15000
            running: true
            repeat: true
            onTriggered: cornerClock.text = Qt.formatDateTime(new Date(), "ddd MMM d, h:mm AP")
        }}
    }}

    // Centered authentic Windows 2000 "Unlock Computer" dialog
    Item {{
        id: dlg
        readonly property real uiScale: Math.max(1.0, Math.min(parent.width / 1600.0, parent.height / 950.0))
        width: 454
        height: 312
        scale: uiScale
        anchors.centerIn: parent

        Rectangle {{ anchors.fill: parent; color: root.cFace }}
        // 2px raised outer Win2000 dialog bevel
        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cLight }}
        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: root.cLight }}
        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cDark }}
        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: root.cDark }}
        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: root.cHighlight }}
        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: root.cHighlight }}
        Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: root.cShadow }}
        Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: root.cShadow }}

        // Active Win2000 horizontal gradient titlebar (#0A246A -> #A6CAF0)
        Rectangle {{
            id: titleBar
            x: 3; y: 3
            width: parent.width - 6
            height: 22
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: root.cNavy }}
                GradientStop {{ position: 1.0; color: root.cTitleEnd }}
            }}
            Text {{
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 6
                text: "Unlock Computer"
                color: "#FFFFFF"
                font.family: "Liberation Sans"
                font.pixelSize: 12
                font.bold: true
            }}
        }}

        // Iconic Win2000 Workstation Banner Strip
        Rectangle {{
            id: banner
            x: 3; y: 26
            width: parent.width - 6
            height: 76
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: "#FFFFFF" }}
                GradientStop {{ position: 0.62; color: "#E6EFF8" }}
                GradientStop {{ position: 1.0; color: "#C6DAF2" }}
            }}

            Row {{
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 20
                spacing: 14

{emblem_qml}

                Column {{
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 1
                    Row {{
                        spacing: 5
                        Text {{ text: "Plasma"; color: "#000000"; font.family: "Liberation Sans"; font.pixelSize: 25; font.weight: Font.Normal }}
                        Text {{ text: "2000"; color: root.cNavy; font.family: "Liberation Sans"; font.pixelSize: 25; font.bold: true }}
                    }}
                    Text {{
                        text: "Professional"
                        color: "#3A6EA5"
                        font.family: "Liberation Sans"
                        font.pixelSize: 13
                        font.bold: true
                    }}
                }}
            }}
        }}

        // Crisp 4px 3-stop blue gradient accent bar under banner (matches SDDM Main.qml)
        Rectangle {{
            x: 3; y: 102
            width: parent.width - 6
            height: 4
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: root.cNavy }}
                GradientStop {{ position: 0.55; color: "{c["desktopBlue"]}" }}
                GradientStop {{ position: 1.0; color: root.cTitleEnd }}
            }}
        }}

        // Native Plasma2000 lock icon + status message
        Row {{
            x: 18; y: 118
            width: parent.width - 36
            spacing: 12

            Kirigami.Icon {{
                width: 32; height: 32
                anchors.verticalCenter: parent.verticalCenter
                source: "system-lock-screen"
                smooth: false
                animated: false
            }}

            Text {{
                width: parent.width - 44
                anchors.verticalCenter: parent.verticalCenter
                wrapMode: Text.WordWrap
                text: "This computer is in use and has been locked.\\nOnly " + ((typeof kscreenlocker_userName !== "undefined" && kscreenlocker_userName) ? kscreenlocker_userName : "the current user") + " can unlock this computer."
                color: root.cText
                font.family: "Liberation Sans"
                font.pixelSize: 12
                lineHeight: 1.25
            }}
        }}

        // User name & Password form fields
        GridLayout {{
            x: 18; y: 164
            width: parent.width - 36
            columns: 2
            columnSpacing: 12
            rowSpacing: 8

            Text {{ text: "User name:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            Item {{
                Layout.fillWidth: true; Layout.preferredHeight: 24
                Rectangle {{ anchors.fill: parent; color: "#ECE9E2" }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: root.cShadow }}
                Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: root.cDark }}
                Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: root.cDark }}
                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: root.cHighlight }}
                Text {{
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left; anchors.leftMargin: 6
                    text: (typeof kscreenlocker_userName !== "undefined" && kscreenlocker_userName) ? kscreenlocker_userName : "user"
                    color: "#404040"
                    font.family: "Liberation Sans"; font.pixelSize: 12
                }}
            }}

            Text {{ text: "Password:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            Item {{
                Layout.fillWidth: true; Layout.preferredHeight: 24
                Rectangle {{ anchors.fill: parent; color: root.cViewBg }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: root.cShadow }}
                Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: root.cDark }}
                Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: root.cDark }}
                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: root.cHighlight }}
                TextInput {{
                    id: passwordField
                    anchors.fill: parent
                    anchors.leftMargin: 6; anchors.rightMargin: 6
                    verticalAlignment: TextInput.AlignVCenter
                    clip: true
                    selectByMouse: true
                    echoMode: TextInput.Password
                    passwordCharacter: "\\u25CF"
                    color: root.cText
                    selectionColor: root.cNavy
                    selectedTextColor: "#FFFFFF"
                    font.family: "Liberation Sans"; font.pixelSize: 12
                    focus: true
                    enabled: !root.unlocking
                    onAccepted: root.submitPassword()
                    Keys.onEscapePressed: {{
                        text = "";
                        root.notification = "";
                    }}
                }}
            }}
        }}

        // Caps Lock / Authentication Status Message
        Text {{
            x: 18; y: 224
            width: parent.width - 36
            wrapMode: Text.WordWrap
            color: root.notification.length > 0 ? "#A80000" : "#804000"
            font.family: "Liberation Sans"; font.pixelSize: 11
            text: {{
                var msgs = [];
                if (capsLockState.locked) msgs.push("Caps Lock is on.");
                if (root.notification.length > 0) msgs.push(root.notification);
                return msgs.join(" ");
            }}
        }}

        // Etched separator above action buttons
        Rectangle {{ x: 12; y: 260; width: parent.width - 24; height: 1; color: root.cShadow }}
        Rectangle {{ x: 12; y: 261; width: parent.width - 24; height: 1; color: root.cHighlight }}

        // Classic Win2000 action buttons (OK default + Cancel + Sleep)
        Row {{
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: 16
            anchors.bottomMargin: 14
            spacing: 8

            Repeater {{
                model: [
                    {{ label: "OK", action: "unlock", isDefault: true }},
                    {{ label: "Cancel", action: "clear", isDefault: false }},
                    {{ label: "Sleep", action: "sleep", isDefault: false }}
                ]
                delegate: Item {{
                    width: 80; height: 24
                    Rectangle {{
                        anchors.fill: parent
                        color: btnMa.pressed ? root.cFacePressed : (btnMa.containsMouse ? root.cFaceHover : root.cFace)
                        border.width: modelData.isDefault ? 1 : 0
                        border.color: "#000000"
                    }}
                    property int inset: modelData.isDefault ? 1 : 0
                    Rectangle {{ x: parent.inset; y: parent.inset; width: parent.width - 2 * parent.inset; height: 1; color: btnMa.pressed ? root.cDark : root.cHighlight }}
                    Rectangle {{ x: parent.inset; y: parent.inset; width: 1; height: parent.height - 2 * parent.inset; color: btnMa.pressed ? root.cDark : root.cHighlight }}
                    Rectangle {{ x: parent.inset; y: parent.height - 1 - parent.inset; width: parent.width - 2 * parent.inset; height: 1; color: btnMa.pressed ? root.cHighlight : root.cDark }}
                    Rectangle {{ x: parent.width - 1 - parent.inset; y: parent.inset; width: 1; height: parent.height - 2 * parent.inset; color: btnMa.pressed ? root.cHighlight : root.cDark }}
                    Rectangle {{ x: parent.inset + 1; y: parent.inset + 1; width: parent.width - 2 * parent.inset - 2; height: 1; color: btnMa.pressed ? root.cShadow : root.cLight }}
                    Rectangle {{ x: parent.inset + 1; y: parent.inset + 1; width: 1; height: parent.height - 2 * parent.inset - 2; color: btnMa.pressed ? root.cShadow : root.cLight }}
                    Rectangle {{ x: parent.inset + 1; y: parent.height - 2 - parent.inset; width: parent.width - 2 * parent.inset - 2; height: 1; color: btnMa.pressed ? root.cLight : root.cShadow }}
                    Rectangle {{ x: parent.width - 2 - parent.inset; y: parent.inset + 1; width: 1; height: parent.height - 2 * parent.inset - 2; color: btnMa.pressed ? root.cLight : root.cShadow }}
                    Text {{
                        anchors.centerIn: parent
                        anchors.horizontalCenterOffset: btnMa.pressed ? 1 : 0
                        anchors.verticalCenterOffset: btnMa.pressed ? 1 : 0
                        text: modelData.label
                        color: root.cText
                        font.family: "Liberation Sans"; font.pixelSize: 12
                    }}
                    MouseArea {{
                        id: btnMa
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: {{
                            if (modelData.action === "unlock") root.submitPassword();
                            else if (modelData.action === "clear") {{
                                passwordField.text = "";
                                root.notification = "";
                                passwordField.forceActiveFocus();
                            }} else if (modelData.action === "sleep" && sessionManagement.canSuspend) {{
                                sessionManagement.suspend();
                            }}
                        }}
                    }}
                }}
            }}
        }}
    }}
}}
"""
    write_text(ls_dir / "LockScreen.qml", lockscreen_qml)

    lock_osd_qml = f"""import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

Item {{
    id: osd
    objectName: "onScreenDisplay"
    visible: false

    property int timeout: 1800
    property var osdValue: 0
    property int osdMaxValue: 100
    property string osdAdditionalText: ""
    property string icon: ""
    property bool showingProgress: false

    readonly property color cFace: "{c["face"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"
    readonly property color cLight: "{c["bevelLight"]}"
    readonly property color cShadow: "{c["bevelShadow"]}"
    readonly property color cDark: "{c["bevelDark"]}"
    readonly property color cNavy: "{c["selectionBg"]}"
    readonly property color cText: "{c["text"]}"

    width: Math.max(248, osdRow.implicitWidth + 24)
    height: 46

    function show() {{
        osd.visible = true;
        hideAnimation.restart();
    }}

    // Classic Win2000 2px raised OSD dialog box
    Rectangle {{ anchors.fill: parent; color: osd.cFace }}
    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: osd.cLight }}
    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: osd.cLight }}
    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: osd.cDark }}
    Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: osd.cDark }}
    Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: osd.cHighlight }}
    Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: osd.cHighlight }}
    Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: osd.cShadow }}
    Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: osd.cShadow }}

    RowLayout {{
        id: osdRow
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 10
        spacing: 10

        Kirigami.Icon {{
            Layout.preferredWidth: 24
            Layout.preferredHeight: 24
            source: osd.icon
            smooth: false
            animated: false
            visible: valid
        }}

        // Segmented Win2000 cobalt progress trough
        Item {{
            visible: osd.showingProgress
            Layout.fillWidth: true
            Layout.preferredWidth: 150
            Layout.preferredHeight: 16
            Rectangle {{ anchors.fill: parent; color: osd.cFace }}
            Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: osd.cShadow }}
            Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: osd.cShadow }}
            Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: osd.cHighlight }}
            Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: osd.cHighlight }}

            Row {{
                anchors.fill: parent
                anchors.margins: 2
                spacing: 2
                clip: true
                readonly property real ratio: Math.max(0, Math.min(1, Number(osd.osdValue) / Math.max(1, osd.osdMaxValue)))
                readonly property int maxBlocks: Math.max(1, Math.floor((width + 2) / 10))
                readonly property int activeBlocks: Math.round(ratio * maxBlocks)
                Repeater {{
                    model: parent.activeBlocks
                    delegate: Rectangle {{
                        width: 8
                        height: parent.height
                        color: osd.cNavy
                    }}
                }}
            }}
        }}

        Text {{
            text: osd.showingProgress ? (Math.round(Number(osd.osdValue)) + "%") : String(osd.osdValue || osd.osdAdditionalText || "")
            color: osd.cText
            font.family: "Liberation Sans"
            font.pixelSize: 12
            Layout.alignment: Qt.AlignVCenter
        }}
    }}

    SequentialAnimation {{
        id: hideAnimation
        PauseAnimation {{ duration: osd.timeout }}
        NumberAnimation {{
            target: osd
            property: "opacity"
            from: 1
            to: 0
            duration: 180
        }}
        ScriptAction {{
            script: {{
                osd.visible = false;
                osd.opacity = 1;
                osd.icon = "";
                osd.osdValue = 0;
            }}
        }}
    }}
}}
"""
    write_text(ls_dir / "LockOsd.qml", lock_osd_qml)
    return ls_dir
