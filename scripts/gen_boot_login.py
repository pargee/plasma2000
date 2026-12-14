"""Generate optional system-level Windows 2000 Professional login & boot assets:
- SDDM Login Theme (dist/sddm/themes/Plasma2000): Authentic "Log On to Plasma 2000" dialog
- Plymouth Boot Splash (dist/plymouth/themes/plasma2000): Classic workstation startup splash
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from common import DIST_DIR, ensure_dir, find_real_start_emblem, write_text


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    h = value.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _load_font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
            "/usr/share/fonts/TTF/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont | ImageFont.ImageFont) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def _render_plymouth_assets(ply_dir: Path, c: dict[str, str]) -> None:
    """Render crisp 2x (1280x960) Windows 2000 workstation boot card PNG + 3 cobalt progress blocks."""
    s = 2  # Native 2x resolution for crisp 4K display and clean downscaling on 1080p/1440p
    w, h = 640 * s, 480 * s
    img = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Outer crisp classic border (#404040)
    border_col = hex_to_rgb(c["bevelDark"])
    for b in range(s):
        draw.rectangle([b, b, w - 1 - b, h - 1 - b], outline=border_col)

    hero_h = int(round(h * 0.72))

    # Subtle pale slate-blue upper header band (#E6EFF8 -> #F4F8FC -> #FFFFFF)
    band_h = int(round(hero_h * 0.34))
    for x in range(s, w - s):
        t = (x - s) / max(1, (w - 2 * s) - 1)
        if t <= 0.55:
            u = t / 0.55
            col = (
                int(230 + (244 - 230) * u),
                int(239 + (248 - 239) * u),
                int(248 + (252 - 248) * u),
            )
        else:
            u = (t - 0.55) / 0.45
            col = (
                int(244 + (255 - 244) * u),
                int(248 + (255 - 248) * u),
                int(252 + (255 - 252) * u),
            )
        draw.line([(x, s), (x, band_h)], fill=col)

    # Top-left edition tag ("KDE Plasma 6 Workstation")
    font_tag = _load_font(12 * s, bold=True)
    draw.text((28 * s, 20 * s), "KDE Plasma 6 Workstation", fill=(90, 107, 130), font=font_tag)

    # Top-right 5-step classic blue pixel squares
    for idx, col_hex in enumerate(["#D6E4F2", "#B8D0EA", "#8FB4DF", "#3A6EA5", "#0A246A"]):
        bx = w - 24 * s - (5 - idx) * 16 * s + 4 * s
        by = 18 * s
        draw.rectangle([bx, by, bx + 12 * s - 1, by + 12 * s - 1], fill=hex_to_rgb(col_hex))

    # Centerpiece: Authentic SE98/Redmond97 4-pane waving flag + "Plasma 2000" + "Professional"
    font_plasma = _load_font(42 * s, bold=False)
    font_2000 = _load_font(44 * s, bold=True)
    font_pro = _load_font(17 * s, bold=True)
    font_sub = _load_font(11 * s, bold=False)

    w_plasma, h_plasma = _text_size(draw, "Plasma", font_plasma)
    w_2000, h_2000 = _text_size(draw, "2000", font_2000)
    pro_text = "Professional"
    w_pro, h_pro = _text_size(draw, pro_text, font_pro)

    emblem_src = find_real_start_emblem(48)
    flag_w, flag_h = (64 * s, 64 * s) if emblem_src is not None else (74 * s, 62 * s)
    gap_flag_text = 18 * s
    gap_words = 8 * s
    wordmark_w = max(w_plasma + gap_words + w_2000, w_pro)
    total_row_w = flag_w + gap_flag_text + wordmark_w

    row_x = (w - total_row_w) // 2
    row_cy = int(round(hero_h * 0.50))

    # Draw authentic 4-pane waving flag centered vertically on row_cy
    fx = row_x
    fy = row_cy - flag_h // 2
    if emblem_src is not None:
        flag_img = Image.open(emblem_src).convert("RGBA").resize((flag_w, flag_h), Image.Resampling.NEAREST)
        img.paste(flag_img, (fx, fy), flag_img)
    else:
        trail = [
            (2, 14, "#000000"), (10, 14, "#000000"), (18, 12, "#000000"),
            (2, 24, "#E52B1E"), (10, 24, "#E52B1E"), (18, 22, "#E52B1E"),
            (2, 34, "#1C74E4"), (10, 34, "#1C74E4"), (18, 32, "#1C74E4"),
            (2, 44, "#000000"), (10, 44, "#000000"), (18, 42, "#000000"),
        ]
        for dx, dy, col_hex in trail:
            draw.rectangle(
                [fx + dx * s, fy + dy * s, fx + (dx + 6) * s - 1, fy + (dy + 6) * s - 1],
                fill=hex_to_rgb(col_hex),
            )
        draw.rectangle([fx + 26 * s, fy + 6 * s, fx + 70 * s - 1, fy + 54 * s - 1], fill=(0, 0, 0))
        draw.rectangle([fx + 30 * s, fy + 11 * s, fx + 46 * s - 1, fy + 28 * s - 1], fill=(255, 24, 24))
        draw.rectangle([fx + 50 * s, fy + 9 * s, fx + 66 * s - 1, fy + 26 * s - 1], fill=(0, 212, 0))
        draw.rectangle([fx + 30 * s, fy + 32 * s, fx + 46 * s - 1, fy + 49 * s - 1], fill=(0, 88, 255))
        draw.rectangle([fx + 50 * s, fy + 30 * s, fx + 66 * s - 1, fy + 47 * s - 1], fill=(255, 224, 0))

    # Draw "Plasma 2000" + "Professional"
    tx = row_x + flag_w + gap_flag_text
    block_h = max(h_plasma, h_2000) + 14 * s + h_pro
    ty = row_cy - block_h // 2 - 4 * s
    draw.text((tx, ty + 2 * s), "Plasma", fill=(0, 0, 0), font=font_plasma)
    draw.text((tx + w_plasma + gap_words, ty), "2000", fill=hex_to_rgb(c["selectionBg"]), font=font_2000)
    draw.text((tx + 2 * s, ty + max(h_plasma, h_2000) + 14 * s), pro_text, fill=(58, 110, 165), font=font_pro)

    # Centered subtitle under emblem
    sub_text = "Built on KDE Plasma 6 Technology"
    w_sub, _ = _text_size(draw, sub_text, font_sub)
    draw.text(((w - w_sub) // 2, row_cy + flag_h // 2 + 22 * s), sub_text, fill=(96, 104, 112), font=font_sub)

    # Crisp 3-stop cool-blue gradient accent stripe (#0A246A -> #3A6EA5 -> #A6CAF0)
    bar_h = 7 * s
    c0 = hex_to_rgb(c["titleActiveStart"])
    c1 = hex_to_rgb(c["desktopBlue"])
    c2 = hex_to_rgb(c["titleActiveEnd"])
    for x in range(s, w - s):
        t = (x - s) / max(1, (w - 2 * s) - 1)
        if t <= 0.55:
            u = t / 0.55
            col = tuple(int(c0[i] + (c1[i] - c0[i]) * u) for i in range(3))
        else:
            u = (t - 0.55) / 0.45
            col = tuple(int(c1[i] + (c2[i] - c1[i]) * u) for i in range(3))
        draw.line([(x, hero_h), (x, hero_h + bar_h - 1)], fill=col)

    # Lower classic putty progress zone (#D4D0C8)
    lower_y = hero_h + bar_h
    draw.rectangle([s, lower_y, w - 1 - s, h - 1 - s], fill=hex_to_rgb(c["face"]))

    # "Starting up Plasma 2000..." status label
    font_status = _load_font(12 * s, bold=True)
    status_text = "Starting up Plasma 2000..."
    w_stat, _ = _text_size(draw, status_text, font_status)
    draw.text(((w - w_stat) // 2, lower_y + 24 * s), status_text, fill=hex_to_rgb(c["text"]), font=font_status)

    # Sunken Win2000 2px progress trough (340x20 logical = 680x40 at 2x)
    tx1, ty1 = 150 * s, lower_y + 48 * s
    tx2, ty2 = 490 * s - 1, lower_y + 68 * s - 1
    draw.rectangle([tx1, ty1, tx2, ty2], fill=hex_to_rgb(c["viewBg"]))
    for k in range(s):
        draw.line([(tx1, ty1 + k), (tx2, ty1 + k)], fill=hex_to_rgb(c["bevelShadow"]))
        draw.line([(tx1 + k, ty1), (tx1 + k, ty2)], fill=hex_to_rgb(c["bevelShadow"]))
        draw.line([(tx1 + s, ty1 + s + k), (tx2 - s, ty1 + s + k)], fill=hex_to_rgb(c["bevelDark"]))
        draw.line([(tx1 + s + k, ty1 + s), (tx1 + s + k, ty2 - s)], fill=hex_to_rgb(c["bevelDark"]))
        draw.line([(tx1, ty2 - k), (tx2, ty2 - k)], fill=hex_to_rgb(c["bevelHighlight"]))
        draw.line([(tx2 - k, ty1), (tx2 - k, ty2)], fill=hex_to_rgb(c["bevelHighlight"]))

    # Footer label
    font_foot = _load_font(10 * s, bold=False)
    foot_text = "Plasma2000 Classic Desktop Suite"
    w_foot, _ = _text_size(draw, foot_text, font_foot)
    draw.text(((w - w_foot) // 2, lower_y + 82 * s), foot_text, fill=(96, 96, 96), font=font_foot)

    img.save(ply_dir / "splash_card.png", format="PNG", optimize=True)

    # 3 classic shaded Win2000 cobalt progress blocks (28x28 at 2x, matching Splash.qml)
    for idx, col_hex in enumerate(["#3A6EA5", "#1F4B8E", c["selectionBg"]]):
        blk = Image.new("RGB", (14 * s, 14 * s), hex_to_rgb(col_hex))
        blk.save(ply_dir / f"progress_block_{idx}.png", format="PNG", optimize=True)


def generate_boot_login(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> tuple[Path, Path]:
    meta = tokens["meta"]
    c = tokens["colors"]

    # -------------------------------------------------------------------------
    # 1. SDDM Login Theme (dist/sddm/themes/Plasma2000)
    # -------------------------------------------------------------------------
    sddm_dir = ensure_dir(out_root / "sddm" / "themes" / meta["id"])
    emblem_src = find_real_start_emblem(48)
    has_sddm_emblem = emblem_src is not None
    if emblem_src is not None:
        shutil.copy2(emblem_src, sddm_dir / "emblem.png")

    sddm_emblem_qml = (
        """                Image {
                    width: 48; height: 48
                    source: Qt.resolvedUrl("emblem.png")
                    sourceSize: Qt.size(48, 48)
                    fillMode: Image.PreserveAspectFit
                    smooth: false
                    anchors.verticalCenter: parent.verticalCenter
                }"""
        if has_sddm_emblem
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

Rectangle {{
    id: root
    width: 1920
    height: 1080
    color: "{c["desktopBlue"]}"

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

    property string errorText: ""
    property bool loggingIn: false
    property int selectedSessionIndex: (typeof sessionModel !== "undefined" && sessionModel && sessionModel.lastIndex >= 0) ? sessionModel.lastIndex : 0
    property bool sessionMenuOpen: false

    function currentSessionName() {{
        if (sessionNames.count > 0) {{
            var idx = Math.max(0, Math.min(root.selectedSessionIndex, sessionNames.count - 1));
            var it = sessionNames.itemAt(idx);
            if (it && it.sessionLabel.length > 0) return it.sessionLabel;
        }}
        return "Plasma (Wayland)";
    }}

    Repeater {{
        id: sessionNames
        model: (typeof sessionModel !== "undefined" && sessionModel) ? sessionModel : 0
        delegate: Item {{
            visible: false
            readonly property string sessionLabel: (typeof model !== "undefined" && model && model.name) ? String(model.name) : ""
        }}
    }}

    Connections {{
        target: (typeof sddm !== "undefined") ? sddm : null
        ignoreUnknownSignals: true
        function onLoginFailed() {{
            root.loggingIn = false;
            root.errorText = "The system could not log you on. Make sure your user name and password are correct.";
            passwordField.text = "";
            passwordField.forceActiveFocus();
        }}
        function onLoginSucceeded() {{
            root.loggingIn = false;
            root.errorText = "";
        }}
    }}

    function doLogin() {{
        if (root.loggingIn) return;
        root.sessionMenuOpen = false;
        if (userField.text.trim().length === 0) {{
            root.errorText = "Enter your user name to log on.";
            userField.forceActiveFocus();
            return;
        }}
        root.errorText = "";
        root.loggingIn = true;
        sddm.login(userField.text.trim(), passwordField.text, root.selectedSessionIndex);
    }}

    Component.onCompleted: {{
        if (userField.text.length > 0) {{
            passwordField.forceActiveFocus();
        }} else {{
            userField.forceActiveFocus();
        }}
    }}

    // Click outside dropdown to close it and refocus password
    MouseArea {{
        anchors.fill: parent
        onPressed: {{
            root.sessionMenuOpen = false;
            if (userField.text.length > 0) passwordField.forceActiveFocus();
            else userField.forceActiveFocus();
        }}
    }}

    // Subtle classic workstation hostname in bottom-left
    Text {{
        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.leftMargin: 18
        anchors.bottomMargin: 14
        color: "#D6E6F7"
        font.family: "Liberation Sans"
        font.pixelSize: Math.round(13 * dlg.uiScale)
        text: (typeof sddm !== "undefined" && sddm && sddm.hostName) ? sddm.hostName : ""
    }}

    // Subtle classic clock in bottom-right (matches LockScreen.qml)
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

    // Centered authentic Windows 2000 "Log On to Plasma 2000" dialog (scales cleanly on 4K)
    Item {{
        id: dlg
        readonly property real uiScale: Math.max(1.0, Math.min(parent.width / 1600.0, parent.height / 950.0))
        width: 454
        height: root.errorText.length > 0 ? 318 : 292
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
                GradientStop {{ position: 0.62; color: "#E6EFF8" }}
                GradientStop {{ position: 1.0; color: "#C6DAF2" }}
            }}

            Row {{
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 20
                spacing: 14

{sddm_emblem_qml}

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

        // Crisp 4px blue gradient accent bar under banner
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

        // Form fields with authentic 2px sunken Win2000 bevels
        GridLayout {{
            id: formGrid
            x: 20; y: 122
            width: parent.width - 40
            columns: 2
            columnSpacing: 14
            rowSpacing: 10

            Text {{ text: "User name:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            Item {{
                Layout.fillWidth: true; Layout.preferredHeight: 24
                Rectangle {{ anchors.fill: parent; color: root.cViewBg }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: root.cShadow }}
                Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: root.cDark }}
                Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: root.cDark }}
                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: root.cHighlight }}
                Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: root.cLight }}
                Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: root.cLight }}
                TextInput {{
                    id: userField
                    anchors.fill: parent
                    anchors.leftMargin: 6; anchors.rightMargin: 6
                    verticalAlignment: TextInput.AlignVCenter
                    clip: true
                    selectByMouse: true
                    selectionColor: root.cNavy
                    selectedTextColor: "#FFFFFF"
                    text: (typeof userModel !== "undefined" && userModel) ? userModel.lastUser : ""
                    color: root.cText
                    font.family: "Liberation Sans"; font.pixelSize: 12
                    KeyNavigation.tab: passwordField
                    onAccepted: passwordField.forceActiveFocus()
                    onActiveFocusChanged: if (activeFocus) root.sessionMenuOpen = false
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
                Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: root.cLight }}
                Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: root.cLight }}
                TextInput {{
                    id: passwordField
                    anchors.fill: parent
                    anchors.leftMargin: 6; anchors.rightMargin: 6
                    verticalAlignment: TextInput.AlignVCenter
                    clip: true
                    selectByMouse: true
                    selectionColor: root.cNavy
                    selectedTextColor: "#FFFFFF"
                    echoMode: TextInput.Password
                    passwordCharacter: "\\u25CF"
                    color: root.cText
                    font.family: "Liberation Sans"; font.pixelSize: 12
                    focus: true
                    KeyNavigation.tab: userField
                    onAccepted: root.doLogin()
                    onActiveFocusChanged: if (activeFocus) root.sessionMenuOpen = false
                }}
            }}

            Text {{ text: "Session:"; color: root.cText; font.family: "Liberation Sans"; font.pixelSize: 12 }}
            // Authentic Windows 2000 sunken ComboBox with raised drop-arrow button
            Item {{
                id: sessionCombo
                Layout.fillWidth: true; Layout.preferredHeight: 24
                z: 20

                Rectangle {{ anchors.fill: parent; color: root.cViewBg }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cShadow }}
                Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: root.cShadow }}
                Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: root.cDark }}
                Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: root.cDark }}
                Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: root.cHighlight }}
                Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: root.cHighlight }}
                Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: root.cLight }}
                Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: root.cLight }}

                Text {{
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left; anchors.leftMargin: 6
                    anchors.right: comboArrowBtn.left; anchors.rightMargin: 4
                    elide: Text.ElideRight
                    text: root.currentSessionName()
                    color: root.cText
                    font.family: "Liberation Sans"; font.pixelSize: 12
                }}

                // Classic 16x20 raised drop-arrow button on right edge
                Item {{
                    id: comboArrowBtn
                    anchors.right: parent.right; anchors.rightMargin: 2
                    anchors.top: parent.top; anchors.topMargin: 2
                    anchors.bottom: parent.bottom; anchors.bottomMargin: 2
                    width: 17

                    Rectangle {{ anchors.fill: parent; color: comboMa.pressed ? root.cFacePressed : root.cFace }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: comboMa.pressed ? root.cShadow : root.cLight }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: comboMa.pressed ? root.cShadow : root.cLight }}
                    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: comboMa.pressed ? root.cHighlight : root.cDark }}
                    Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: comboMa.pressed ? root.cHighlight : root.cDark }}
                    Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: comboMa.pressed ? root.cFace : root.cHighlight }}
                    Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: comboMa.pressed ? root.cFace : root.cHighlight }}
                    Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: comboMa.pressed ? root.cFace : root.cShadow }}
                    Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: comboMa.pressed ? root.cFace : root.cShadow }}

                    // Crisp 7x4 downward triangle glyph
                    Item {{
                        width: 7; height: 4
                        anchors.centerIn: parent
                        anchors.horizontalCenterOffset: comboMa.pressed ? 1 : 0
                        anchors.verticalCenterOffset: comboMa.pressed ? 1 : 0
                        Rectangle {{ x: 0; y: 0; width: 7; height: 1; color: root.cText }}
                        Rectangle {{ x: 1; y: 1; width: 5; height: 1; color: root.cText }}
                        Rectangle {{ x: 2; y: 2; width: 3; height: 1; color: root.cText }}
                        Rectangle {{ x: 3; y: 3; width: 1; height: 1; color: root.cText }}
                    }}
                }}

                MouseArea {{
                    id: comboMa
                    anchors.fill: parent
                    onClicked: root.sessionMenuOpen = !root.sessionMenuOpen
                }}

                // Classic 1px black-bordered Win2000 dropdown popup list
                Rectangle {{
                    visible: root.sessionMenuOpen
                    x: 0; y: parent.height
                    width: parent.width
                    height: Math.min(sessionList.contentHeight + 2, 140)
                    color: root.cViewBg
                    border.width: 1
                    border.color: "#000000"
                    z: 50

                    ListView {{
                        id: sessionList
                        anchors.fill: parent
                        anchors.margins: 1
                        clip: true
                        model: (typeof sessionModel !== "undefined" && sessionModel) ? sessionModel : 0
                        delegate: Rectangle {{
                            width: sessionList.width
                            height: 20
                            color: (itemMa.containsMouse || index === root.selectedSessionIndex) ? root.cNavy : root.cViewBg
                            Text {{
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.left: parent.left; anchors.leftMargin: 5
                                anchors.right: parent.right; anchors.rightMargin: 5
                                elide: Text.ElideRight
                                text: model.name
                                color: (itemMa.containsMouse || index === root.selectedSessionIndex) ? "#FFFFFF" : root.cText
                                font.family: "Liberation Sans"; font.pixelSize: 12
                            }}
                            MouseArea {{
                                id: itemMa
                                anchors.fill: parent
                                hoverEnabled: true
                                onClicked: {{
                                    root.selectedSessionIndex = index;
                                    root.sessionMenuOpen = false;
                                    passwordField.forceActiveFocus();
                                }}
                            }}
                        }}
                    }}
                }}
            }}
        }}

        // Error message area
        Text {{
            visible: root.errorText.length > 0
            x: 20; y: 226
            width: parent.width - 40
            wrapMode: Text.WordWrap
            text: root.errorText
            color: "#A80000"
            font.family: "Liberation Sans"; font.pixelSize: 11
        }}

        // Horizontal etched Win2000 separator line above buttons
        Rectangle {{
            x: 16; y: parent.height - 50
            width: parent.width - 32
            height: 1
            color: root.cShadow
        }}
        Rectangle {{
            x: 16; y: parent.height - 49
            width: parent.width - 32
            height: 1
            color: root.cHighlight
        }}

        // Bottom classic beveled action buttons (with authentic default-button black frame on OK)
        Row {{
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: 16
            anchors.bottomMargin: 14
            spacing: 8

            Repeater {{
                model: [
                    {{ label: root.loggingIn ? "Logging on..." : "OK", action: "login", isDefault: true }},
                    {{ label: "Restart", action: "reboot", isDefault: false }},
                    {{ label: "Shut Down", action: "poweroff", isDefault: false }}
                ]
                delegate: Item {{
                    width: 80; height: 24
                    opacity: enabledBtn ? 1.0 : 0.55
                    readonly property bool enabledBtn:
                        modelData.action === "login" ? !root.loggingIn :
                        modelData.action === "reboot" ? ((typeof sddm === "undefined" || !sddm) ? true : sddm.canReboot) :
                        ((typeof sddm === "undefined" || !sddm) ? true : sddm.canPowerOff)

                    // 1px black outer ring for default OK button
                    Rectangle {{
                        anchors.fill: parent
                        color: "transparent"
                        border.width: modelData.isDefault ? 1 : 0
                        border.color: "#000000"
                    }}

                    Item {{
                        anchors.fill: parent
                        anchors.margins: modelData.isDefault ? 1 : 0
                        Rectangle {{ anchors.fill: parent; color: btnMa.pressed ? root.cFacePressed : (btnMa.containsMouse ? root.cFaceHover : root.cFace) }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: btnMa.pressed ? root.cDark : root.cHighlight }}
                        Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: btnMa.pressed ? root.cDark : root.cHighlight }}
                        Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: btnMa.pressed ? root.cHighlight : root.cDark }}
                        Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: btnMa.pressed ? root.cHighlight : root.cDark }}
                        Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: btnMa.pressed ? root.cShadow : root.cLight }}
                        Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: btnMa.pressed ? root.cShadow : root.cLight }}
                        Rectangle {{ x: 1; y: parent.height - 2; width: parent.width - 2; height: 1; color: btnMa.pressed ? root.cFace : root.cShadow }}
                        Rectangle {{ x: parent.width - 2; y: 1; width: 1; height: parent.height - 2; color: btnMa.pressed ? root.cFace : root.cShadow }}
                        Text {{
                            anchors.centerIn: parent
                            anchors.horizontalCenterOffset: btnMa.pressed ? 1 : 0
                            anchors.verticalCenterOffset: btnMa.pressed ? 1 : 0
                            text: modelData.label
                            color: root.cText
                            font.family: "Liberation Sans"; font.pixelSize: 12
                        }}
                    }}

                    MouseArea {{
                        id: btnMa
                        anchors.fill: parent
                        hoverEnabled: true
                        enabled: parent.enabledBtn
                        onClicked: {{
                            if (modelData.action === "login") root.doLogin();
                            else if (modelData.action === "reboot" && typeof sddm !== "undefined") sddm.reboot();
                            else if (modelData.action === "poweroff" && typeof sddm !== "undefined") sddm.powerOff();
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

raw_card = Image("splash_card.png");

// Scale relative to 2x native 1280x960 artwork so 4K renders 1:1 native and 1080p scales cleanly
screen_w = Window.GetWidth();
screen_h = Window.GetHeight();
target_scale = Math.Min(screen_w / 1100.0, screen_h / 760.0);
if (target_scale < 1.0) target_scale = 1.0;
if (target_scale > 2.0) target_scale = 2.0;

rel = target_scale / 2.0;
card_w = Math.Int(raw_card.GetWidth() * rel);
card_h = Math.Int(raw_card.GetHeight() * rel);
if (rel < 0.995) {
    card_img = raw_card.Scale(card_w, card_h);
} else {
    card_img = raw_card;
}

card_sprite = Sprite(card_img);
cx = Math.Int((screen_w - card_w) / 2);
cy = Math.Int((screen_h - card_h) / 2);
card_sprite.SetPosition(cx, cy, 1);

blocks = [];
block_w = Math.Int(28 * rel);
block_h = Math.Int(28 * rel);
block_step = Math.Int(34 * rel);
for (i = 0; i < 3; i++) {
    raw_blk = Image("progress_block_" + i + ".png");
    if (rel < 0.995) {
        blk_img = raw_blk.Scale(block_w, block_h);
    } else {
        blk_img = raw_blk;
    }
    blocks[i] = Sprite(blk_img);
    blocks[i].SetZ(2);
    blocks[i].SetOpacity(0);
}

// Trough geometry matches _render_plymouth_assets() at 2x (hero_h=691, bar_h=14, lower_y=705, trough at x=300..979, y=801..840)
trough_x = cx + Math.Int(306 * rel);
trough_y = cy + Math.Int(807 * rel);
trough_w = Math.Int(668 * rel);
runner_span = Math.Int(108 * rel);
step_px = Math.Int(Math.Max(2, 8 * rel));
pos = 0;

fun refresh_callback() {
    pos = (pos + step_px) % (trough_w + runner_span);
    for (i = 0; i < 3; i++) {
        bx = trough_x + pos - runner_span + i * block_step;
        if (bx >= trough_x && bx <= trough_x + trough_w - block_w) {
            blocks[i].SetPosition(bx, trough_y, 2);
            blocks[i].SetOpacity(1);
        } else {
            blocks[i].SetOpacity(0);
        }
    }
}
Plymouth.SetRefreshFunction(refresh_callback);

// Clean status / LUKS passphrase prompt rendering below the boot card
msg_sprite = Sprite();
msg_sprite.SetZ(10);

fun show_message_line(text) {
    if (text && text != "") {
        img = Image.Text(text, 0.84, 0.90, 0.97);
        msg_sprite.SetImage(img);
        msg_sprite.SetPosition(Math.Int((screen_w - img.GetWidth()) / 2), cy + card_h + Math.Int(24 * rel), 10);
        msg_sprite.SetOpacity(1);
    } else {
        msg_sprite.SetOpacity(0);
    }
}

Plymouth.SetMessageFunction(show_message_line);

fun display_password_callback(prompt, bullets) {
    stars = "";
    for (i = 0; i < bullets; i++) stars += "*";
    label = prompt;
    if (!label || label == "") label = "Passphrase:";
    show_message_line(label + "  " + stars);
}
Plymouth.SetDisplayPasswordFunction(display_password_callback);

fun display_normal_callback() {
    show_message_line("");
}
Plymouth.SetDisplayNormalFunction(display_normal_callback);
""",
    )

    return sddm_dir, ply_dir
