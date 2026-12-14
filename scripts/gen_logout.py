"""Generate the authentic Windows 2000 Professional "Shut Down / Log Off Plasma 2000"
KDE Logout Screen inside the Plasma2000 Look & Feel package (contents/logout/).

- All-options Leave / Ctrl+Alt+Del mode: authentic Win2000 "Shut Down Plasma 2000"
  dialog with Workstation banner, "What do you want the computer to do?" sunken ComboBox,
  black regular helper description, and OK / Cancel buttons.
- Explicit Log Out mode (Start Menu -> Log Out): authentic compact Win2000
  "Log Off Plasma 2000" dialog (no top banner) with the real 32x32 golden key icon,
  "Are you sure you want to log off?", and Yes / No buttons.
- Explicit Restart / Shut Down confirmation: full Win2000 banner + real 32x32 CRT icon
  + Yes / No buttons.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, find_real_start_emblem, write_text


def generate_logout(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    lnf_id = meta["lookAndFeelId"]
    logout_dir = ensure_dir(out_root / "plasma" / "look-and-feel" / lnf_id / "contents" / "logout")

    emblem_src = find_real_start_emblem(48)
    has_emblem = emblem_src is not None
    if emblem_src is not None:
        shutil.copy2(emblem_src, logout_dir / "emblem.png")

    timer_js = """.pragma library

var callbacks = [];

function addCancelAutoTriggerCallback(callback) {
    callbacks.push(callback);
}

function cancelAutoTrigger() {
    for (var i = 0; i < callbacks.length; i++) {
        if (callbacks[i]) {
            callbacks[i]();
        }
    }
}
"""
    write_text(logout_dir / "timer.js", timer_js)

    controlsowner_js = """.pragma library

var controls = null;
"""
    write_text(logout_dir / "controlsowner.js", controlsowner_js)

    logout_qml = f"""import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Window

import "timer.js" as AutoTriggerTimer
import "controlsowner.js" as ControlsOwner

Item {{
    id: root

    // Required signals expected by ksmserver-logout-greeter
    signal logoutRequested()
    signal haltRequested()
    signal haltUpdateRequested()
    signal suspendRequested(int spdMethod)
    signal rebootRequested()
    signal rebootRequested2(int opt)
    signal rebootUpdateRequested()
    signal cancelRequested()
    signal lockScreenRequested()
    signal cancelSoftwareUpdateRequested()

    function sleepRequested() {{
        root.suspendRequested(2);
    }}

    function hibernateRequested() {{
        root.suspendRequested(4);
    }}

    property real timeout: 30
    property real remainingTime: root.timeout
    readonly property bool countingDown: countDownTimer.running
    property bool installUpdates: (typeof softwareUpdatePending !== "undefined") ? Boolean(softwareUpdatePending) : false

    readonly property bool showAllOptions: (typeof sdtype !== "undefined" && typeof ShutdownType !== "undefined")
        ? (sdtype === ShutdownType.ShutdownTypeDefault)
        : true

    readonly property bool isRebootMode: (typeof sdtype !== "undefined" && typeof ShutdownType !== "undefined")
        ? (sdtype === ShutdownType.ShutdownTypeReboot)
        : false

    readonly property bool isHaltMode: (typeof sdtype !== "undefined" && typeof ShutdownType !== "undefined")
        ? (sdtype === ShutdownType.ShutdownTypeHalt)
        : false

    readonly property bool isLogoutMode: !showAllOptions && !isRebootMode && !isHaltMode

    function triggerPrimaryAction() {{
        if (isRebootMode) {{
            if (installUpdates && typeof softwareUpdatePending !== "undefined" && softwareUpdatePending) {{
                rebootUpdateRequested();
            }} else {{
                rebootRequested();
            }}
        }} else if (isHaltMode) {{
            if (installUpdates && typeof softwareUpdatePending !== "undefined" && softwareUpdatePending) {{
                haltUpdateRequested();
            }} else {{
                haltRequested();
            }}
        }} else {{
            logoutRequested();
        }}
    }}

    function stopAutoCountdown() {{
        AutoTriggerTimer.cancelAutoTrigger();
    }}

    Component {{
        id: controlsComponent
        LogoutControls {{}}
    }}

    function ensureControlsExist() {{
        if (!ControlsOwner.controls) {{
            ControlsOwner.controls = controlsComponent.createObject(root);
        }}
        if (ControlsOwner.controls && ControlsOwner.controls.parent === root) {{
            ControlsOwner.controls.forceActiveFocus();
        }}
    }}

    Component.onCompleted: ensureControlsExist()

    HoverHandler {{
        onHoveredChanged: {{
            if (hovered) {{
                if (root.Window.window) {{
                    root.Window.window.requestActivate();
                }}
                if (ControlsOwner.controls && ControlsOwner.controls.parent !== root) {{
                    ControlsOwner.controls.parent = root;
                }}
                if (ControlsOwner.controls) {{
                    ControlsOwner.controls.forceActiveFocus();
                }}
            }}
        }}
    }}

    QQC2.Action {{
        onTriggered: root.cancelRequested()
        shortcut: "Escape"
    }}

    onRemainingTimeChanged: {{
        if (remainingTime <= 0 && !showAllOptions) {{
            triggerPrimaryAction();
        }}
    }}

    Timer {{
        id: countDownTimer
        running: !root.showAllOptions
        repeat: true
        interval: 1000
        onTriggered: root.remainingTime--
        Component.onCompleted: {{
            AutoTriggerTimer.addCancelAutoTriggerCallback(function() {{
                countDownTimer.running = false;
            }});
        }}
    }}

    // Subtle classic Win2000 dimmed desktop scrim
    Rectangle {{
        id: backgroundRect
        anchors.fill: parent
        color: "#0C1829"
        opacity: 0.65
    }}

    // Click outside the centered dialog to cancel
    MouseArea {{
        anchors.fill: parent
        onClicked: root.cancelRequested()
    }}
}}
"""
    write_text(logout_dir / "Logout.qml", logout_qml)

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
                    width: 48; height: 40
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
                        ctx.fillStyle = "#000000"; ctx.fillRect(17, 4, 29, 31);
                        ctx.fillStyle = "#FF1818"; ctx.fillRect(20, 7, 10, 11);
                        ctx.fillStyle = "#00D400"; ctx.fillRect(33, 6, 10, 11);
                        ctx.fillStyle = "#0058FF"; ctx.fillRect(20, 21, 10, 11);
                        ctx.fillStyle = "#FFE000"; ctx.fillRect(33, 20, 10, 11);
                    }
                }"""
    )

    controls_qml = f"""import QtQuick
import QtQuick.Layouts
import org.kde.coreaddons as KCoreAddons
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.sessions

Item {{
    id: controls
    anchors.fill: parent
    focus: true

    readonly property Item hostRoot: parent
    readonly property bool showAllOptions: hostRoot ? hostRoot.showAllOptions : true
    readonly property bool isRebootMode: hostRoot ? hostRoot.isRebootMode : false
    readonly property bool isHaltMode: hostRoot ? hostRoot.isHaltMode : false
    readonly property bool isLogoutMode: hostRoot ? hostRoot.isLogoutMode : false
    // Authentic Windows 2000: "Log Off Windows" is a compact dialog without the top banner
    readonly property bool compactLogoffDialog: isLogoutMode

    readonly property color cFace: "{c["face"]}"
    readonly property color cFaceHover: "{c["faceHover"]}"
    readonly property color cFacePressed: "{c["facePressed"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"
    readonly property color cLight: "{c["bevelLight"]}"
    readonly property color cShadow: "{c["bevelShadow"]}"
    readonly property color cDark: "{c["bevelDark"]}"
    readonly property color cNavy: "{c["selectionBg"]}"
    readonly property color cTitleEnd: "{c["titleActiveEnd"]}"
    readonly property color cDesktopBlue: "{c["desktopBlue"]}"
    readonly property color cViewBg: "{c["viewBg"]}"
    readonly property color cText: "{c["text"]}"
    readonly property color cTextMuted: "{c["textMuted"]}"
    readonly property color cWarn: "{c["neutral"]}"

    property bool comboOpen: false
    property int selectedIndex: 0

    KCoreAddons.KUser {{
        id: kuser
    }}

    SessionsModel {{
        id: otherSessionsModel
        includeUnusedSessions: false
        includeOwnSession: false
    }}

    readonly property string displayUserName: (kuser.loginName && kuser.loginName.length > 0)
        ? kuser.loginName
        : ((kuser.fullName && kuser.fullName.length > 0) ? kuser.fullName : "current user")

    readonly property bool hasUpdates: (typeof softwareUpdatePending !== "undefined") && Boolean(softwareUpdatePending)
    readonly property bool allowShutdown: (typeof maysd === "undefined") ? true : Boolean(maysd)
    readonly property bool allowLogout: (typeof canLogout === "undefined") ? true : Boolean(canLogout)
    readonly property bool allowSuspend: (typeof spdMethods !== "undefined" && spdMethods && spdMethods.SuspendState) ? true : false
    readonly property bool allowHibernate: (typeof spdMethods !== "undefined" && spdMethods && spdMethods.HibernateState) ? true : false
    readonly property bool showFirmwareNotice: (typeof rebootToFirmwareSetup !== "undefined") && Boolean(rebootToFirmwareSetup)
    readonly property bool showBootMenuNotice: (typeof rebootToBootLoaderMenu !== "undefined") && Boolean(rebootToBootLoaderMenu)
    readonly property string bootEntryNotice: (typeof rebootToBootLoaderEntry !== "undefined" && rebootToBootLoaderEntry) ? String(rebootToBootLoaderEntry) : ""
    readonly property bool showOtherUsersWarning: otherSessionsModel.count > 0 && (!isLogoutMode || showAllOptions)

    readonly property var actionOptions: {{
        var opts = [];
        if (allowShutdown) {{
            opts.push({{
                id: "shutdown",
                label: hasUpdates ? "Install updates and shut down" : "Shut down",
                description: hasUpdates
                    ? "Installs pending software updates, ends your session, and shuts down the computer."
                    : "Ends your session and shuts down the computer so that you can safely turn off power.",
                icon: hasUpdates ? "system-shutdown-update" : "system-shutdown"
            }});
            opts.push({{
                id: "reboot",
                label: hasUpdates ? "Install updates and restart" : "Restart",
                description: hasUpdates
                    ? "Installs pending software updates, ends your session, and restarts the computer."
                    : "Ends your session, shuts down the computer, and starts it again.",
                icon: hasUpdates ? "system-reboot-update" : "system-reboot"
            }});
        }}
        if (allowLogout) {{
            opts.push({{
                id: "logout",
                label: "Log off " + displayUserName,
                description: "Ends your session, leaving the computer running on full power.",
                icon: "system-log-out"
            }});
        }}
        if (allowSuspend) {{
            opts.push({{
                id: "suspend",
                label: "Stand by",
                description: "Maintains your session, keeping the computer running on low power with data still in memory.",
                icon: "system-suspend"
            }});
        }}
        if (allowHibernate) {{
            opts.push({{
                id: "hibernate",
                label: "Hibernate",
                description: "Saves your session to disk so that you can safely turn off power.",
                icon: "system-suspend-hibernate"
            }});
        }}
        return opts;
    }}

    readonly property var currentOption: (actionOptions.length > 0)
        ? actionOptions[Math.max(0, Math.min(selectedIndex, actionOptions.length - 1))]
        : {{ id: "logout", label: "Log off", description: "Ends your session.", icon: "system-log-out" }}

    readonly property string dialogTitle: {{
        if (showAllOptions) return "Shut Down Plasma 2000";
        if (isRebootMode) return "Restart Plasma 2000";
        if (isHaltMode) return "Shut Down Plasma 2000";
        return "Log Off Plasma 2000";
    }}

    readonly property string confirmIcon: {{
        if (isRebootMode) return hasUpdates ? "system-reboot-update" : "system-reboot";
        if (isHaltMode) return hasUpdates ? "system-shutdown-update" : "system-shutdown";
        return "system-log-out";
    }}

    readonly property string confirmPrompt: {{
        if (isRebootMode) {{
            return "Are you sure you want to restart the computer?";
        }}
        if (isHaltMode) {{
            return "Are you sure you want to shut down the computer?";
        }}
        return "Are you sure you want to log off?";
    }}

    readonly property string countdownLabel: {{
        if (!hostRoot || !hostRoot.countingDown) {{
            return "";
        }}
        var secs = Math.max(0, Math.round(hostRoot.remainingTime));
        var unit = secs === 1 ? "1 second" : (secs + " seconds");
        if (isRebootMode) {{
            return (hostRoot.installUpdates && hasUpdates)
                ? ("Installing updates and restarting in " + unit + ".")
                : ("Restarting automatically in " + unit + ".");
        }}
        if (isHaltMode) {{
            return (hostRoot.installUpdates && hasUpdates)
                ? ("Installing updates and shutting down in " + unit + ".")
                : ("Shutting down automatically in " + unit + ".");
        }}
        return "Logging off automatically in " + unit + ".";
    }}

    readonly property string extraNoticeText: {{
        var notices = [];
        if (showOtherUsersWarning) {{
            notices.push(otherSessionsModel.count === 1
                ? "Note: 1 other user is currently logged on and may lose unsaved work."
                : ("Note: " + otherSessionsModel.count + " other users are currently logged on and may lose unsaved work."));
        }}
        if (showFirmwareNotice) {{
            var uefi = (typeof isUefi !== "undefined") && Boolean(isUefi);
            notices.push(uefi
                ? "On restart, this computer will enter UEFI firmware settings."
                : "On restart, this computer will enter firmware setup.");
        }}
        if (showBootMenuNotice) {{
            notices.push("On restart, this computer will enter the boot loader menu.");
        }}
        if (bootEntryNotice.length > 0) {{
            notices.push("On restart, this computer will switch to " + bootEntryNotice + ".");
        }}
        return notices.join("\\n");
    }}

    function executeSelected() {{
        if (!hostRoot) return;
        if (!showAllOptions) {{
            hostRoot.triggerPrimaryAction();
            return;
        }}
        var opt = currentOption;
        if (!opt) return;
        if (opt.id === "shutdown") {{
            if (hasUpdates) hostRoot.haltUpdateRequested();
            else hostRoot.haltRequested();
        }} else if (opt.id === "reboot") {{
            if (hasUpdates) hostRoot.rebootUpdateRequested();
            else hostRoot.rebootRequested();
        }} else if (opt.id === "logout") {{
            hostRoot.logoutRequested();
        }} else if (opt.id === "suspend") {{
            hostRoot.sleepRequested();
        }} else if (opt.id === "hibernate") {{
            hostRoot.hibernateRequested();
        }}
    }}

    Keys.onEscapePressed: {{
        if (comboOpen) {{
            comboOpen = false;
        }} else if (hostRoot) {{
            hostRoot.cancelRequested();
        }}
    }}
    Keys.onReturnPressed: executeSelected()
    Keys.onEnterPressed: executeSelected()
    Keys.onUpPressed: {{
        if (showAllOptions && actionOptions.length > 0) {{
            selectedIndex = (selectedIndex - 1 + actionOptions.length) % actionOptions.length;
        }} else if (hostRoot) {{
            hostRoot.stopAutoCountdown();
        }}
    }}
    Keys.onDownPressed: {{
        if (showAllOptions && actionOptions.length > 0) {{
            selectedIndex = (selectedIndex + 1) % actionOptions.length;
        }} else if (hostRoot) {{
            hostRoot.stopAutoCountdown();
        }}
    }}
    Keys.onPressed: function(event) {{
        if (hostRoot && !showAllOptions && event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter && event.key !== Qt.Key_Escape) {{
            hostRoot.stopAutoCountdown();
        }}
    }}

    // Centered authentic Windows 2000 dialog
    Item {{
        id: dlg
        readonly property real uiScale: Math.max(1.0, Math.min(controls.width / 1600.0, controls.height / 950.0))
        width: controls.compactLogoffDialog ? 336 : 454
        height: Math.max(
            controls.compactLogoffDialog ? 142 : (controls.showAllOptions ? 268 : 232),
            bodyContent.y + bodyContent.implicitHeight + (controls.compactLogoffDialog ? 54 : 62)
        )
        scale: uiScale
        anchors.centerIn: parent

        // Swallow clicks inside the dialog so clicking blank chrome doesn't cancel
        MouseArea {{
            anchors.fill: parent
            onPressed: controls.comboOpen = false
        }}

        Rectangle {{ anchors.fill: parent; color: controls.cFace }}
        // 2px raised outer Win2000 dialog bevel
        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: controls.cLight }}
        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: controls.cLight }}
        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: controls.cDark }}
        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: controls.cDark }}
        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: controls.cHighlight }}
        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: controls.cHighlight }}
        Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: controls.cShadow }}
        Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: controls.cShadow }}

        // Active Win2000 horizontal gradient titlebar (#0A246A -> #A6CAF0)
        Rectangle {{
            id: titleBar
            x: 3; y: 3
            width: parent.width - 6
            height: 22
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: controls.cNavy }}
                GradientStop {{ position: 1.0; color: controls.cTitleEnd }}
            }}

            Text {{
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 6
                anchors.right: closeBtn.left
                anchors.rightMargin: 6
                elide: Text.ElideRight
                text: controls.dialogTitle
                color: "#FFFFFF"
                font.family: "Liberation Sans"
                font.pixelSize: 12
                font.bold: true
            }}

            // Classic Win2000 raised [X] close button
            Item {{
                id: closeBtn
                anchors.right: parent.right
                anchors.rightMargin: 3
                anchors.verticalCenter: parent.verticalCenter
                width: 18; height: 16

                Rectangle {{ anchors.fill: parent; color: closeMa.pressed ? controls.cFacePressed : controls.cFace }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: closeMa.pressed ? controls.cDark : controls.cHighlight }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: closeMa.pressed ? controls.cDark : controls.cHighlight }}
                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: closeMa.pressed ? controls.cHighlight : controls.cDark }}
                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: closeMa.pressed ? controls.cHighlight : controls.cDark }}
                Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: closeMa.pressed ? controls.cShadow : controls.cLight }}
                Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: closeMa.pressed ? controls.cShadow : controls.cLight }}
                Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: closeMa.pressed ? controls.cFace : controls.cShadow }}
                Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: closeMa.pressed ? controls.cFace : controls.cShadow }}

                Canvas {{
                    anchors.centerIn: parent
                    anchors.horizontalCenterOffset: closeMa.pressed ? 1 : 0
                    anchors.verticalCenterOffset: closeMa.pressed ? 1 : 0
                    width: 8; height: 7
                    onPaint: {{
                        var ctx = getContext("2d");
                        ctx.clearRect(0, 0, width, height);
                        ctx.fillStyle = "#000000";
                        for (var i = 0; i < 7; i++) {{
                            ctx.fillRect(i, i, 2, 1);
                            ctx.fillRect(6 - i, i, 2, 1);
                        }}
                    }}
                }}

                MouseArea {{
                    id: closeMa
                    anchors.fill: parent
                    onClicked: if (controls.hostRoot) controls.hostRoot.cancelRequested()
                }}
            }}
        }}

        // Iconic Win2000 Workstation Banner Strip (shown on Shut Down / Restart; omitted on compact Log Off dialog)
        Rectangle {{
            id: banner
            visible: !controls.compactLogoffDialog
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
                        Text {{ text: "2000"; color: controls.cNavy; font.family: "Liberation Sans"; font.pixelSize: 25; font.bold: true }}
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

        // Crisp 4px 3-stop blue gradient accent bar under banner
        Rectangle {{
            visible: !controls.compactLogoffDialog
            x: 3; y: 102
            width: parent.width - 6
            height: 4
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: controls.cNavy }}
                GradientStop {{ position: 0.55; color: controls.cDesktopBlue }}
                GradientStop {{ position: 1.0; color: controls.cTitleEnd }}
            }}
        }}

        // Main dialog body
        RowLayout {{
            id: bodyContent
            x: 18
            y: controls.compactLogoffDialog ? 40 : 120
            width: parent.width - 36
            spacing: 14
            z: 20

            // Crisp 32x32 authentic Win98/2000 icon from active icon theme
            Kirigami.Icon {{
                Layout.preferredWidth: 32
                Layout.preferredHeight: 32
                Layout.alignment: controls.compactLogoffDialog ? Qt.AlignVCenter : Qt.AlignTop
                Layout.topMargin: controls.compactLogoffDialog ? 0 : 2
                source: controls.showAllOptions ? controls.currentOption.icon : controls.confirmIcon
                smooth: false
                animated: false
            }}

            ColumnLayout {{
                Layout.fillWidth: true
                spacing: controls.compactLogoffDialog ? 4 : 8

                // Mode A: Authentic Win2000 "Shut Down" ComboBox + black regular helper description
                Text {{
                    visible: controls.showAllOptions
                    Layout.fillWidth: true
                    text: "What do you want the computer to do?"
                    color: controls.cText
                    font.family: "Liberation Sans"
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                }}

                Item {{
                    id: actionCombo
                    visible: controls.showAllOptions
                    Layout.fillWidth: true
                    Layout.preferredHeight: 24
                    z: 30

                    Rectangle {{ anchors.fill: parent; color: controls.cViewBg }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: controls.cShadow }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: controls.cShadow }}
                    Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: controls.cDark }}
                    Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: controls.cDark }}
                    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: controls.cHighlight }}
                    Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: controls.cHighlight }}
                    Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: controls.cLight }}
                    Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: controls.cLight }}

                    Text {{
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left; anchors.leftMargin: 6
                        anchors.right: comboArrowBtn.left; anchors.rightMargin: 4
                        elide: Text.ElideRight
                        text: controls.currentOption.label
                        color: controls.cText
                        font.family: "Liberation Sans"
                        font.pixelSize: 12
                    }}

                    Item {{
                        id: comboArrowBtn
                        anchors.right: parent.right; anchors.rightMargin: 2
                        anchors.top: parent.top; anchors.topMargin: 2
                        anchors.bottom: parent.bottom; anchors.bottomMargin: 2
                        width: 17

                        Rectangle {{ anchors.fill: parent; color: comboMa.pressed ? controls.cFacePressed : controls.cFace }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: comboMa.pressed ? controls.cShadow : controls.cLight }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: comboMa.pressed ? controls.cShadow : controls.cLight }}
                        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: comboMa.pressed ? controls.cHighlight : controls.cDark }}
                        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: comboMa.pressed ? controls.cHighlight : controls.cDark }}
                        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: comboMa.pressed ? controls.cFace : controls.cHighlight }}
                        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: comboMa.pressed ? controls.cFace : controls.cHighlight }}
                        Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: comboMa.pressed ? controls.cFace : controls.cShadow }}
                        Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: comboMa.pressed ? controls.cFace : controls.cShadow }}

                        Item {{
                            width: 7; height: 4
                            anchors.centerIn: parent
                            anchors.horizontalCenterOffset: comboMa.pressed ? 1 : 0
                            anchors.verticalCenterOffset: comboMa.pressed ? 1 : 0
                            Rectangle {{ x: 0; y: 0; width: 7; height: 1; color: controls.cText }}
                            Rectangle {{ x: 1; y: 1; width: 5; height: 1; color: controls.cText }}
                            Rectangle {{ x: 2; y: 2; width: 3; height: 1; color: controls.cText }}
                            Rectangle {{ x: 3; y: 3; width: 1; height: 1; color: controls.cText }}
                        }}
                    }}

                    MouseArea {{
                        id: comboMa
                        anchors.fill: parent
                        onClicked: controls.comboOpen = !controls.comboOpen
                    }}

                    // Classic 1px black-bordered Win2000 dropdown popup list
                    Rectangle {{
                        visible: controls.comboOpen
                        x: 0; y: parent.height
                        width: parent.width
                        height: Math.min(optionsList.contentHeight + 2, 160)
                        color: controls.cViewBg
                        border.width: 1
                        border.color: "#000000"
                        z: 60

                        ListView {{
                            id: optionsList
                            anchors.fill: parent
                            anchors.margins: 1
                            clip: true
                            model: controls.actionOptions
                            delegate: Rectangle {{
                                width: optionsList.width
                                height: 22
                                color: (optMa.containsMouse || index === controls.selectedIndex) ? controls.cNavy : controls.cViewBg
                                Text {{
                                    anchors.verticalCenter: parent.verticalCenter
                                    anchors.left: parent.left; anchors.leftMargin: 6
                                    anchors.right: parent.right; anchors.rightMargin: 6
                                    elide: Text.ElideRight
                                    text: modelData.label
                                    color: (optMa.containsMouse || index === controls.selectedIndex) ? "#FFFFFF" : controls.cText
                                    font.family: "Liberation Sans"
                                    font.pixelSize: 12
                                }}
                                MouseArea {{
                                    id: optMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    onClicked: {{
                                        controls.selectedIndex = index;
                                        controls.comboOpen = false;
                                    }}
                                }}
                            }}
                        }}
                    }}
                }}

                // Authentic Win2000 description: same regular 12px black text as prompt
                Text {{
                    visible: controls.showAllOptions
                    Layout.fillWidth: true
                    text: controls.currentOption.description
                    color: controls.cText
                    font.family: "Liberation Sans"
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                    lineHeight: 1.2
                }}

                // Mode B: Single-action confirmation (Start Menu Log Out / Restart / Shut Down)
                Text {{
                    visible: !controls.showAllOptions
                    Layout.fillWidth: true
                    text: controls.confirmPrompt
                    color: controls.cText
                    font.family: "Liberation Sans"
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                    lineHeight: 1.25
                }}

                Text {{
                    visible: !controls.showAllOptions && controls.countdownLabel.length > 0
                    Layout.fillWidth: true
                    text: controls.countdownLabel
                    color: controls.cTextMuted
                    font.family: "Liberation Sans"
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                    lineHeight: 1.2
                }}

                // Optional classic Win2000 checkbox when software updates are pending
                Row {{
                    visible: !controls.showAllOptions && controls.hasUpdates && (controls.isRebootMode || controls.isHaltMode)
                    spacing: 6
                    Item {{
                        width: 13; height: 13
                        anchors.verticalCenter: parent.verticalCenter
                        Rectangle {{ anchors.fill: parent; color: controls.cViewBg }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: controls.cShadow }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: controls.cShadow }}
                        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: controls.cDark }}
                        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: controls.cDark }}
                        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: controls.cHighlight }}
                        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: controls.cHighlight }}
                        Canvas {{
                            visible: controls.hostRoot && controls.hostRoot.installUpdates
                            anchors.fill: parent
                            onPaint: {{
                                var ctx = getContext("2d");
                                ctx.clearRect(0, 0, width, height);
                                ctx.fillStyle = "#000000";
                                ctx.fillRect(3, 6, 2, 2);
                                ctx.fillRect(4, 7, 2, 2);
                                ctx.fillRect(5, 8, 2, 2);
                                ctx.fillRect(6, 7, 2, 2);
                                ctx.fillRect(7, 6, 2, 2);
                                ctx.fillRect(8, 5, 2, 2);
                                ctx.fillRect(9, 4, 2, 2);
                            }}
                        }}
                        MouseArea {{
                            anchors.fill: parent
                            onClicked: {{
                                if (controls.hostRoot) {{
                                    controls.hostRoot.stopAutoCountdown();
                                    controls.hostRoot.installUpdates = !controls.hostRoot.installUpdates;
                                }}
                            }}
                        }}
                    }}
                    Text {{
                        anchors.verticalCenter: parent.verticalCenter
                        text: "Install pending software updates"
                        color: controls.cText
                        font.family: "Liberation Sans"
                        font.pixelSize: 12
                        MouseArea {{
                            anchors.fill: parent
                            onClicked: {{
                                if (controls.hostRoot) {{
                                    controls.hostRoot.stopAutoCountdown();
                                    controls.hostRoot.installUpdates = !controls.hostRoot.installUpdates;
                                }}
                            }}
                        }}
                    }}
                }}

                // System warnings / boot notices if active
                Text {{
                    visible: controls.extraNoticeText.length > 0
                    Layout.fillWidth: true
                    text: controls.extraNoticeText
                    color: controls.cWarn
                    font.family: "Liberation Sans"
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                    lineHeight: 1.25
                }}
            }}
        }}

        // Horizontal etched Win2000 separator line above buttons (banner dialogs only)
        Rectangle {{
            visible: !controls.compactLogoffDialog
            x: 16; y: parent.height - 46
            width: parent.width - 32
            height: 1
            color: controls.cShadow
        }}
        Rectangle {{
            visible: !controls.compactLogoffDialog
            x: 16; y: parent.height - 45
            width: parent.width - 32
            height: 1
            color: controls.cHighlight
        }}

        // Bottom classic beveled Win2000 pushbuttons (80x24px; centered on compact Log Off, right-aligned on Shut Down)
        Row {{
            anchors.horizontalCenter: controls.compactLogoffDialog ? parent.horizontalCenter : undefined
            anchors.right: controls.compactLogoffDialog ? undefined : parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: 16
            anchors.bottomMargin: 12
            spacing: 8
            z: 5

            Repeater {{
                model: controls.showAllOptions
                    ? [
                        {{ label: "OK", action: "confirm", isDefault: true }},
                        {{ label: "Cancel", action: "cancel", isDefault: false }}
                    ]
                    : [
                        {{ label: "Yes", action: "confirm", isDefault: true }},
                        {{ label: "No", action: "cancel", isDefault: false }}
                    ]
                delegate: Item {{
                    width: 80; height: 24

                    Rectangle {{
                        anchors.fill: parent
                        color: "transparent"
                        border.width: modelData.isDefault ? 1 : 0
                        border.color: "#000000"
                    }}

                    Item {{
                        anchors.fill: parent
                        anchors.margins: modelData.isDefault ? 1 : 0
                        Rectangle {{ anchors.fill: parent; color: btnMa.pressed ? controls.cFacePressed : (btnMa.containsMouse ? controls.cFaceHover : controls.cFace) }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: btnMa.pressed ? controls.cDark : controls.cHighlight }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: btnMa.pressed ? controls.cDark : controls.cHighlight }}
                        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: btnMa.pressed ? controls.cHighlight : controls.cDark }}
                        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: btnMa.pressed ? controls.cHighlight : controls.cDark }}
                        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: btnMa.pressed ? controls.cShadow : controls.cLight }}
                        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: btnMa.pressed ? controls.cShadow : controls.cLight }}
                        Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: btnMa.pressed ? controls.cFace : controls.cShadow }}
                        Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: btnMa.pressed ? controls.cFace : controls.cShadow }}

                        Text {{
                            anchors.centerIn: parent
                            anchors.horizontalCenterOffset: btnMa.pressed ? 1 : 0
                            anchors.verticalCenterOffset: btnMa.pressed ? 1 : 0
                            text: modelData.label
                            color: controls.cText
                            font.family: "Liberation Sans"
                            font.pixelSize: 12
                        }}
                    }}

                    MouseArea {{
                        id: btnMa
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: {{
                            if (modelData.action === "confirm") {{
                                controls.executeSelected();
                            }} else if (controls.hostRoot) {{
                                controls.hostRoot.cancelRequested();
                            }}
                        }}
                    }}
                }}
            }}
        }}
    }}
}}
"""
    write_text(logout_dir / "LogoutControls.qml", controls_qml)
    return logout_dir
