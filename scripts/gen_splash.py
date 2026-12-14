"""Generate the authentic Windows 2000 Professional workstation QML Splash Screen
inside the Plasma2000 Look & Feel package (contents/splash/Splash.qml).
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, find_real_start_emblem, write_text


def generate_splash(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    lnf_id = meta["lookAndFeelId"]
    splash_dir = ensure_dir(out_root / "plasma" / "look-and-feel" / lnf_id / "contents" / "splash")

    emblem_src = find_real_start_emblem(48)
    has_emblem = emblem_src is not None
    if emblem_src is not None:
        shutil.copy2(emblem_src, splash_dir / "emblem.png")

    emblem_qml = (
        """                    Image {
                        width: Math.round(64 * card.cardScale)
                        height: Math.round(64 * card.cardScale)
                        source: Qt.resolvedUrl("emblem.png")
                        fillMode: Image.PreserveAspectFit
                        smooth: false
                        anchors.verticalCenter: parent.verticalCenter
                    }"""
        if has_emblem
        else """                    Canvas {
                        width: Math.round(74 * card.cardScale)
                        height: Math.round(62 * card.cardScale)
                        anchors.verticalCenter: parent.verticalCenter
                        onPaint: {
                            var ctx = getContext("2d")
                            ctx.clearRect(0, 0, width, height)
                            var s = card.cardScale
                            var trail = [
                                [2, 14, "#000000"], [10, 14, "#000000"], [18, 12, "#000000"],
                                [2, 24, "#E52B1E"], [10, 24, "#E52B1E"], [18, 22, "#E52B1E"],
                                [2, 34, "#1C74E4"], [10, 34, "#1C74E4"], [18, 32, "#1C74E4"],
                                [2, 44, "#000000"], [10, 44, "#000000"], [18, 42, "#000000"],
                            ]
                            for (var i = 0; i < trail.length; i++) {
                                ctx.fillStyle = trail[i][2]
                                ctx.fillRect(trail[i][0] * s, trail[i][1] * s, 6 * s, 6 * s)
                            }
                            ctx.fillStyle = "#000000"
                            ctx.fillRect(26 * s, 6 * s, 44 * s, 48 * s)
                            ctx.fillStyle = "#FF1818"
                            ctx.fillRect(30 * s, 11 * s, 16 * s, 17 * s)
                            ctx.fillStyle = "#00D400"
                            ctx.fillRect(50 * s, 9 * s, 16 * s, 17 * s)
                            ctx.fillStyle = "#0058FF"
                            ctx.fillRect(30 * s, 32 * s, 16 * s, 17 * s)
                            ctx.fillStyle = "#FFE000"
                            ctx.fillRect(50 * s, 30 * s, 16 * s, 17 * s)
                        }
                    }"""
    )

    splash_qml = f"""import QtQuick
import QtQuick.Layouts

Rectangle {{
    id: root
    color: "#000000"

    property int stage: 0

    // Classic Windows 2000 640x480 centered workstation boot card (scales cleanly on 4K)
    Item {{
        id: card
        readonly property real cardScale: Math.max(1.0, Math.min(parent.width / 1100.0, parent.height / 760.0))
        width: Math.round(640 * cardScale)
        height: Math.round(480 * cardScale)
        anchors.centerIn: parent

        // Crisp 1px classic border around the startup card
        Rectangle {{
            anchors.fill: parent
            color: "#FFFFFF"
            border.width: 1
            border.color: "#404040"
        }}

        // Upper crisp white hero canvas with subtle cool Win2000 steel-blue geometric bands
        Item {{
            id: hero
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.margins: 1
            height: Math.round(parent.height * 0.72)
            clip: true

            // Subtle pale slate-blue diagonal/vertical graphic motif (Win2000 boot screen homage)
            Rectangle {{
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.right: parent.right
                height: Math.round(parent.height * 0.34)
                gradient: Gradient {{
                    orientation: Gradient.Horizontal
                    GradientStop {{ position: 0.0; color: "#E6EFF8" }}
                    GradientStop {{ position: 0.55; color: "#F4F8FC" }}
                    GradientStop {{ position: 1.0; color: "#FFFFFF" }}
                }}
            }}

            // Soft geometric pixel blocks on upper-right evoking classic 2000 workstation art
            Row {{
                anchors.top: parent.top
                anchors.right: parent.right
                anchors.topMargin: Math.round(18 * card.cardScale)
                anchors.rightMargin: Math.round(24 * card.cardScale)
                spacing: Math.round(4 * card.cardScale)
                Repeater {{
                    model: ["#D6E4F2", "#B8D0EA", "#8FB4DF", "#3A6EA5", "#0A246A"]
                    delegate: Rectangle {{
                        width: Math.round(12 * card.cardScale)
                        height: Math.round(12 * card.cardScale)
                        color: modelData
                    }}
                }}
            }}

            // Top-left subtle edition tag
            Text {{
                anchors.top: parent.top
                anchors.left: parent.left
                anchors.topMargin: Math.round(20 * card.cardScale)
                anchors.leftMargin: Math.round(28 * card.cardScale)
                text: "KDE Plasma 6 Workstation"
                color: "#5A6B82"
                font.family: "Liberation Sans"
                font.pixelSize: Math.round(12 * card.cardScale)
                font.bold: true
            }}

            // Centerpiece: Iconic 4-color flag + "Plasma 2000" + "Professional"
            Column {{
                anchors.centerIn: parent
                anchors.verticalCenterOffset: Math.round(8 * card.cardScale)
                spacing: Math.round(10 * card.cardScale)

                Row {{
                    anchors.horizontalCenter: parent.horizontalCenter
                    spacing: Math.round(18 * card.cardScale)

{emblem_qml}

                    Column {{
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: Math.round(2 * card.cardScale)

                        Row {{
                            spacing: Math.round(6 * card.cardScale)
                            Text {{
                                text: "Plasma"
                                color: "#000000"
                                font.family: "Liberation Sans"
                                font.pixelSize: Math.round(42 * card.cardScale)
                                font.weight: Font.Normal
                                anchors.baseline: verNum.baseline
                            }}
                            Text {{
                                id: verNum
                                text: "2000"
                                color: "{c["selectionBg"]}"
                                font.family: "Liberation Sans"
                                font.pixelSize: Math.round(44 * card.cardScale)
                                font.bold: true
                            }}
                        }}

                        Text {{
                            text: "Professional"
                            color: "#3A6EA5"
                            font.family: "Liberation Sans"
                            font.pixelSize: Math.round(17 * card.cardScale)
                            font.bold: true
                        }}
                    }}
                }}

                Text {{
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Built on KDE Plasma 6 Technology"
                    color: "#606870"
                    font.family: "Liberation Sans"
                    font.pixelSize: Math.round(11 * card.cardScale)
                }}
            }}
        }}

        // Iconic Win2000 cool-blue gradient accent stripe separating hero from progress zone
        Rectangle {{
            id: accentBar
            anchors.top: hero.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: 1
            anchors.rightMargin: 1
            height: Math.round(7 * card.cardScale)
            gradient: Gradient {{
                orientation: Gradient.Horizontal
                GradientStop {{ position: 0.0; color: "{c["titleActiveStart"]}" }}
                GradientStop {{ position: 0.55; color: "{c["desktopBlue"]}" }}
                GradientStop {{ position: 1.0; color: "{c["titleActiveEnd"]}" }}
            }}
        }}

        // Lower classic putty progress zone (#D4D0C8) with animated Win2000 cobalt progress blocks
        Rectangle {{
            anchors.top: accentBar.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.leftMargin: 1
            anchors.rightMargin: 1
            anchors.bottomMargin: 1
            color: "{c["face"]}"

            Column {{
                anchors.centerIn: parent
                spacing: Math.round(10 * card.cardScale)

                Text {{
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: root.stage >= 5 ? "Loading personal settings..." : "Starting up Plasma 2000..."
                    color: "{c["text"]}"
                    font.family: "Liberation Sans"
                    font.pixelSize: Math.round(12 * card.cardScale)
                    font.bold: true
                }}

                // Sunken Win2000 2px progress trough
                Item {{
                    id: trough
                    width: Math.round(340 * card.cardScale)
                    height: Math.round(20 * card.cardScale)

                    Rectangle {{ anchors.fill: parent; color: "{c["viewBg"]}" }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: "{c["bevelShadow"]}" }}
                    Rectangle {{ anchors.top: parent.top; anchors.left: parent.left; anchors.bottom: parent.bottom; width: 1; color: "{c["bevelShadow"]}" }}
                    Rectangle {{ x: 1; y: 1; width: parent.width - 2; height: 1; color: "{c["bevelDark"]}" }}
                    Rectangle {{ x: 1; y: 1; width: 1; height: parent.height - 2; color: "{c["bevelDark"]}" }}
                    Rectangle {{ anchors.bottom: parent.bottom; anchors.left: parent.left; anchors.right: parent.right; height: 1; color: "{c["bevelHighlight"]}" }}
                    Rectangle {{ anchors.top: parent.top; anchors.right: parent.right; anchors.bottom: parent.bottom; width: 1; color: "{c["bevelHighlight"]}" }}

                    // Animated sliding 3-block Win2000 progress runner
                    Item {{
                        anchors.fill: parent
                        anchors.margins: 3
                        clip: true

                        Row {{
                            id: runner
                            spacing: Math.round(3 * card.cardScale)
                            y: 0
                            height: parent.height

                            Repeater {{
                                model: ["#3A6EA5", "#1F4B8E", "#0A246A"]
                                delegate: Rectangle {{
                                    width: Math.round(14 * card.cardScale)
                                    height: runner.height
                                    color: modelData
                                }}
                            }}

                            NumberAnimation on x {{
                                from: -Math.round(54 * card.cardScale)
                                to: trough.width
                                duration: 1500
                                loops: Animation.Infinite
                                running: true
                            }}
                        }}
                    }}
                }}

                Text {{
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Plasma2000 Classic Desktop Suite"
                    color: "#606060"
                    font.family: "Liberation Sans"
                    font.pixelSize: Math.round(10 * card.cardScale)
                }}
            }}
        }}
    }}
}}
"""
    write_text(splash_dir / "Splash.qml", splash_qml)
    return splash_dir
