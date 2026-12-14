"""Generate optional system-level Windows 2000 Professional login & boot assets:
- SDDM Login Theme (dist/sddm/themes/Plasma2000): Authentic "Log On to Plasma 2000" dialog
- Plymouth Boot Splash (dist/plymouth/themes/plasma2000): Classic workstation startup splash
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from common import DIST_DIR, ensure_dir, write_text


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    h = value.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _render_plymouth_assets(ply_dir: Path, c: dict[str, str]) -> None:
    """Render crisp 640x480 workstation boot card PNG + 14x14 cobalt progress block PNG."""
    w, h = 640, 480
    img = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Outer 1px border
    draw.rectangle([0, 0, w - 1, h - 1], outline=hex_to_rgb(c["bevelDark"]))

    # Subtle upper cool slate-blue header band
    hero_h = int(h * 0.72)
    for x in range(1, w - 1):
        t = x / max(1, w - 2)
        r = int(230 + (255 - 230) * t)
        g = int(239 + (255 - 239) * t)
        b = int(248 + (255 - 248) * t)
        draw.line([(x, 1), (x, int(hero_h * 0.34))], fill=(r, g, b))

    # Subtle pixel squares top-right
    for idx, col in enumerate(["#D6E4F2", "#B8D0EA", "#8FB4DF", "#3A6EA5", "#0A246A"]):
        bx = w - 26 - (5 - idx) * 16
        draw.rectangle([bx, 18, bx + 11, 29], fill=hex_to_rgb(col))

    # Bold 4-pane waving emblem centered
    fx, fy = 175, 132
    trail = [
        (0, 12, "#000000"), (9, 12, "#000000"), (18, 10, "#000000"),
        (0, 22, "#E52B1E"), (9, 22, "#E52B1E"), (18, 20, "#E52B1E"),
        (0, 32, "#1C74E4"), (9, 32, "#1C74E4"), (18, 30, "#1C74E4"),
        (0, 42, "#000000"), (9, 42, "#000000"), (18, 40, "#000000"),
    ]
    for dx, dy, col in trail:
        draw.rectangle([fx + dx, fy + dy, fx + dx + 6, fy + dy + 6], fill=hex_to_rgb(col))
    draw.rectangle([fx + 27, fy + 4, fx + 75, fy + 56], fill=(0, 0, 0))
    draw.rectangle([fx + 32, fy + 10, fx + 49, fy + 28], fill=(255, 24, 24))
    draw.rectangle([fx + 53, fy + 8, fx + 70, fy + 26], fill=(0, 212, 0))
    draw.rectangle([fx + 32, fy + 32, fx + 49, fy + 50], fill=(0, 88, 255))
    draw.rectangle([fx + 53, fy + 30, fx + 70, fy + 48], fill=(255, 224, 0))

    # Crisp cool-blue gradient accent stripe
    start_rgb = hex_to_rgb(c["titleActiveStart"])
    end_rgb = hex_to_rgb(c["titleActiveEnd"])
    for x in range(1, w - 1):
        t = x / max(1, w - 2)
        col = tuple(int(start_rgb[i] + (end_rgb[i] - start_rgb[i]) * t) for i in range(3))
        draw.line([(x, hero_h), (x, hero_h + 6)], fill=col)

    # Lower putty zone (#D4D0C8) + sunken progress trough
    draw.rectangle([1, hero_h + 7, w - 2, h - 2], fill=hex_to_rgb(c["face"]))
    tx1, ty1, tx2, ty2 = 150, hero_h + 52, 490, hero_h + 72
    draw.rectangle([tx1, ty1, tx2, ty2], fill=hex_to_rgb(c["viewBg"]))
    draw.line([(tx1, ty1), (tx2, ty1)], fill=hex_to_rgb(c["bevelShadow"]))
    draw.line([(tx1, ty1), (tx1, ty2)], fill=hex_to_rgb(c["bevelShadow"]))
    draw.line([(tx1 + 1, ty1 + 1), (tx2 - 1, ty1 + 1)], fill=hex_to_rgb(c["bevelDark"]))
    draw.line([(tx1 + 1, ty1 + 1), (tx1 + 1, ty2 - 1)], fill=hex_to_rgb(c["bevelDark"]))
    draw.line([(tx1, ty2), (tx2, ty2)], fill=hex_to_rgb(c["bevelHighlight"]))
    draw.line([(tx2, ty1), (tx2, ty2)], fill=hex_to_rgb(c["bevelHighlight"]))

    img.save(ply_dir / "splash_card.png", format="PNG", optimize=True)

    # 14x14 cobalt progress block
    blk = Image.new("RGB", (14, 14), hex_to_rgb(c["selectionBg"]))
    blk.save(ply_dir / "progress_block.png", format="PNG", optimize=True)


def generate_boot_login(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> tuple[Path, Path]:
    meta = tokens["meta"]
    c = tokens["colors"]

    # -------------------------------------------------------------------------
    # 1. SDDM Login Theme (dist/sddm/themes/Plasma2000)
    # -------------------------------------------------------------------------
    sddm_dir = ensure_dir(out_root / "sddm" / "themes" / meta["id"])
    write_text(
        sddm_dir / "metadata.desktop",
        f"""[SddmGreeterTheme]
Name={meta["displayName"]}
Description=Authentic Windows 2000 Professional Log On dialog for SDDM (Qt6)
Author={meta["author"]}
License={meta["license"]}
Type=sddm-theme
Version={meta["version"]}
MainScript=Main.qml
ConfigFile=theme.conf
QtVersion=6
""",
    )
    write_text(
        sddm_dir / "theme.conf",
        f"""[General]
backgroundColor={c["desktopBlue"]}
faceColor={c["face"]}
""",
    )

    sddm_qml = f"""import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2

Rectangle {{
    id: root
    width: 1920
    height: 1080
    color: "{c["desktopBlue"]}"

    readonly property color cFace: "{c["face"]}"
    readonly property color cHighlight: "{c["bevelHighlight"]}"
    readonly property color cLight: "{c["bevelLight"]}"
    readonly property color cShadow: "{c["bevelShadow"]}"
    readonly property color cDark: "{c["bevelDark"]}"
    readonly property color cNavy: "{c["selectionBg"]}"
    readonly property color cTitleEnd: "{c["titleActiveEnd"]}"
    readonly property color cViewBg: "{c["viewBg"]}"
    readonly property color cText: "{c["text"]}"

    property string errorText: ""

    Connections {{
        target: sddm
        function onLoginFailed() {{
            root.errorText = "The system could not log you on. Make sure your user name and password are correct."
            passwordField.text = ""
            passwordField.forceActiveFocus()
        }}
    }}

    function doLogin() {{
        root.errorText = ""
        sddm.login(userField.text, passwordField.text, sessionBox.currentIndex)
    }}

    // Centered authentic Windows 2000 "Log On to Plasma" dialog
    Item {{
        id: dlg
        width: 446
        height: 294
        anchors.centerIn: parent

        Rectangle {{ anchors.fill: parent; color: root.cFace }}
        // 2px raised outer dialog bevel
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
                text: "Log On to Plasma 2000"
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
                GradientStop {{ position: 0.65; color: "#E6EFF8" }}
                GradientStop {{ position: 1.0; color: "#C6DAF2" }}
            }}

            Row {{
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 20
                spacing: 14

                Canvas {{
                    width: 48; height: 40
                    anchors.verticalCenter: parent.verticalCenter
                    onPaint: {{
                        var ctx = getContext("2d");
                        ctx.clearRect(0, 0, width, height);
                        var trail = [
                            [1, 9, "#000000"], [6, 9, "#000000"], [11, 8, "#000000"],
                            [1, 15, "#E52B1E"], [6, 15, "#E52B1E"], [11, 14, "#E52B1E"],
                            [1, 22, "#1C74E4"], [6, 22, "#1C74E4"], [11, 21, "#1C74E4"],
                            [1, 28, "#000000"], [6, 28, "#000000"], [11, 27, "#000000"],
                        ];
                        for (var i = 0; i < trail.length; i++) {{
                            ctx.fillStyle = trail[i][2];
                            ctx.fillRect(trail[i][0], trail[i][1], 4, 4);
                        }}
                        ctx.fillStyle = "#000000"; ctx.fillRect(17, 4, 29, 31);
                        ctx.fillStyle = "#FF1818"; ctx.fillRect(20, 7, 10, 11);
                        ctx.fillStyle = "#00D400"; ctx.fillRect(33, 6, 10, 11);
                        ctx.fillStyle = "#0058FF"; ctx.fillRect(20, 21, 10, 11);
                        ctx.fillStyle = "#FFE000"; ctx.fillRect(33, 20, 10, 11);
                    }}
                }}

                Column {{
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 2
                    Row {{
                        spacing: 5
                        Text {{ text: "Plasma"; color: "#000000"; font.family: "Liberation Sans"; font.pixelSize: 25; font.bold: true }}
                        Text {{ text: "2000"; color: root.cNavy; font.family: "Liberation Sans"; font.pixelSize: 25; font.bold: true }}
                    }}
                    Text {{
                        text: "P R O F E S S I O N A L   W O R K S T A T I O N"
                        color: "#3A6EA5"
                        font.family: "Liberation Sans"
                        font.pixelSize: 9
                        font.bold: true
                    }}
                }}
            }}
        }}

        // Crisp 4px blue gradient accent bar under banner
        Rectangle {{
            x: 3; y: 102
            width: parent.width - 6
            height: 4
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: root.cNavy }}
                GradientStop {{ position: 1.0; color: root.cTitleEnd }}
            }}
        }}

        // Form fields
        GridLayout {{
            x: 20; y: 120
            width: parent.width - 40
            columns: 2
            columnSpacing: 12
            rowSpacing: 8

            Text {{ text: "User name:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            Rectangle {{
                Layout.fillWidth: true; Layout.preferredHeight: 24; color: root.cViewBg
                border.width: 1; border.color: root.cShadow
                TextInput {{
                    id: userField
                    anchors.fill: parent; anchors.margins: 4
                    text: userModel.lastUser
                    color: root.cText
                    font.family: "Liberation Sans"; font.pixelSize: 12
                    onAccepted: passwordField.forceActiveFocus()
                }}
            }}

            Text {{ text: "Password:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            Rectangle {{
                Layout.fillWidth: true; Layout.preferredHeight: 24; color: root.cViewBg
                border.width: 1; border.color: root.cShadow
                TextInput {{
                    id: passwordField
                    anchors.fill: parent; anchors.margins: 4
                    echoMode: TextInput.Password
                    color: root.cText
                    font.family: "Liberation Sans"; font.pixelSize: 12
                    focus: true
                    onAccepted: root.doLogin()
                }}
            }}

            Text {{ text: "Session:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            QQC2.ComboBox {{
                id: sessionBox
                Layout.fillWidth: true; Layout.preferredHeight: 24
                model: sessionModel
                textRole: "name"
                currentIndex: sessionModel.lastIndex
            }}
        }}

        Text {{
            visible: root.errorText.length > 0
            x: 20; y: 214
            width: parent.width - 40
            wrapMode: Text.WordWrap
            text: root.errorText
            color: "#A80000"
            font.family: "Liberation Sans"; font.pixelSize: 11
        }}

        // Bottom classic beveled action buttons
        Row {{
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: 16
            anchors.bottomMargin: 14
            spacing: 8

            Repeater {{
                model: [
                    {{ label: "OK", action: "login" }},
                    {{ label: "Restart", action: "reboot" }},
                    {{ label: "Shut Down", action: "poweroff" }}
                ]
                delegate: Item {{
                    width: 84; height: 26
                    Rectangle {{ anchors.fill: parent; color: btnMa.pressed ? "#C6C2BA" : root.cFace }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: btnMa.pressed ? root.cDark : root.cHighlight }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: btnMa.pressed ? root.cDark : root.cHighlight }}
                    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: btnMa.pressed ? root.cHighlight : root.cDark }}
                    Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: btnMa.pressed ? root.cHighlight : root.cDark }}
                    Text {{
                        anchors.centerIn: parent
                        text: modelData.label
                        color: root.cText
                        font.family: "Liberation Sans"; font.pixelSize: 12
                    }}
                    MouseArea {{
                        id: btnMa
                        anchors.fill: parent
                        onClicked: {{
                            if (modelData.action === "login") root.doLogin()
                            else if (modelData.action === "reboot") sddm.reboot()
                            else if (modelData.action === "poweroff") sddm.powerOff()
                        }}
                    }}
                }}
            }}
        }}
    }}
}}
"""
    write_text(sddm_dir / "Main.qml", sddm_qml)

    # -------------------------------------------------------------------------
    # 2. Plymouth Boot Splash (dist/plymouth/themes/plasma2000)
    # -------------------------------------------------------------------------
    ply_dir = ensure_dir(out_root / "plymouth" / "themes" / "plasma2000")
    _render_plymouth_assets(ply_dir, c)
    write_text(
        ply_dir / "plasma2000.plymouth",
        """[Plymouth Theme]
Name=Plasma2000
Description=Windows 2000 Professional workstation boot splash
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/plasma2000
ScriptFile=/usr/share/plymouth/themes/plasma2000/plasma2000.script
""",
    )
    write_text(
        ply_dir / "plasma2000.script",
        """Window.SetBackgroundTopColor(0.0, 0.0, 0.0);
Window.SetBackgroundBottomColor(0.0, 0.0, 0.0);

card_img = Image("splash_card.png");
card_sprite = Sprite(card_img);
cx = Window.GetWidth() / 2 - card_img.GetWidth() / 2;
cy = Window.GetHeight() / 2 - card_img.GetHeight() / 2;
card_sprite.SetPosition(cx, cy, 1);

block_img = Image("progress_block.png");
blocks = [];
for (i = 0; i < 3; i++) {
    blocks[i] = Sprite(block_img);
    blocks[i].SetZ(2);
}

trough_x = cx + 154;
trough_y = cy + 400;
trough_w = 332;
pos = 0;

fun refresh_callback() {
    pos = (pos + 4) % (trough_w + 54);
    for (i = 0; i < 3; i++) {
        bx = trough_x + pos - 54 + i * 17;
        if (bx >= trough_x && bx <= trough_x + trough_w - 14) {
            blocks[i].SetPosition(bx, trough_y, 2);
            blocks[i].SetOpacity(1);
        } else {
            blocks[i].SetOpacity(0);
        }
    }
}
Plymouth.SetRefreshFunction(refresh_callback);
""",
    )

    return sddm_dir, ply_dir
