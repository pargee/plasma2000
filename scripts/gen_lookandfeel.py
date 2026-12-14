"""Generate the Plasma2000 Global Theme (look-and-feel) and preview artwork."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from common import DIST_DIR, ensure_dir, hex_to_rgb_tuple, write_json, write_text


def _draw_bevel_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    c: dict[str, tuple[int, int, int]],
    *,
    sunken: bool = False,
    fill: tuple[int, int, int] | None = None,
) -> None:
    x0, y0, x1, y1 = box
    bg = fill if fill is not None else c["face"]
    draw.rectangle([x0, y0, x1, y1], fill=bg)
    if not sunken:
        outer_tl, inner_tl = c["bevelHighlight"], c["bevelLight"]
        outer_br, inner_br = c["bevelDark"], c["bevelShadow"]
    else:
        outer_tl, inner_tl = c["bevelDark"], c["bevelShadow"]
        outer_br, inner_br = c["bevelHighlight"], c["bevelLight"]

    draw.line([(x0, y0), (x1, y0)], fill=outer_tl)
    draw.line([(x0, y0), (x0, y1)], fill=outer_tl)
    draw.line([(x0, y1), (x1, y1)], fill=outer_br)
    draw.line([(x1, y0), (x1, y1)], fill=outer_br)

    draw.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=inner_tl)
    draw.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], fill=inner_tl)
    draw.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=inner_br)
    draw.line([(x1 - 1, y0 + 1), (x1 - 1, y1 - 1)], fill=inner_br)


def _draw_title_gradient(
    img: Image.Image,
    box: tuple[int, int, int, int],
    start: tuple[int, int, int],
    end: tuple[int, int, int],
) -> None:
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(img)
    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        t = (x - x0) / span
        col = tuple(int(start[i] * (1.0 - t) + end[i] * t) for i in range(3))
        draw.line([(x, y0), (x, y1)], fill=col)


def _render_preview(tokens: dict[str, Any], width: int, height: int) -> Image.Image:
    c = {k: hex_to_rgb_tuple(v) for k, v in tokens["colors"].items()}
    img = Image.new("RGB", (width, height), c["desktopBlue"])
    draw = ImageDraw.Draw(img)

    # Background inactive window (top-left)
    wx1, wy1 = int(width * 0.08), int(height * 0.10)
    wx2, wy2 = int(width * 0.58), int(height * 0.68)
    _draw_bevel_box(draw, (wx1, wy1, wx2, wy2), c)
    _draw_title_gradient(img, (wx1 + 4, wy1 + 4, wx2 - 4, wy1 + 26), c["titleInactiveStart"], c["titleInactiveEnd"])
    _draw_bevel_box(draw, (wx1 + 6, wy1 + 32, wx2 - 6, wy2 - 6), c, sunken=True, fill=c["viewBg"])

    # Foreground active window (center-right)
    ax1, ay1 = int(width * 0.24), int(height * 0.20)
    ax2, ay2 = int(width * 0.86), int(height * 0.80)
    _draw_bevel_box(draw, (ax1, ay1, ax2, ay2), c)
    _draw_title_gradient(img, (ax1 + 4, ay1 + 4, ax2 - 4, ay1 + 26), c["titleActiveStart"], c["titleActiveEnd"])
    for i in range(3):
        bx2 = ax2 - 7 - i * 20
        _draw_bevel_box(draw, (bx2 - 17, ay1 + 6, bx2, ay1 + 23), c)
    _draw_bevel_box(draw, (ax1 + 10, ay1 + 36, ax2 - 10, ay2 - 42), c, sunken=True, fill=c["viewBg"])
    _draw_bevel_box(draw, (ax2 - 166, ay2 - 32, ax2 - 92, ay2 - 10), c)
    _draw_bevel_box(draw, (ax2 - 84, ay2 - 32, ax2 - 10, ay2 - 10), c)

    # Classic tooltip overlay (pale yellow)
    tx1, ty1 = int(width * 0.62), int(height * 0.12)
    draw.rectangle([tx1, ty1, tx1 + 110, ty1 + 22], fill=c["tooltipBg"], outline=c["tooltipBorder"])

    # Classic bottom taskbar
    tb_h = 32
    tb_y = height - tb_h
    draw.rectangle([0, tb_y, width - 1, height - 1], fill=c["face"])
    draw.line([(0, tb_y), (width - 1, tb_y)], fill=c["bevelLight"])
    draw.line([(0, tb_y + 1), (width - 1, tb_y + 1)], fill=c["bevelHighlight"])

    _draw_bevel_box(draw, (4, tb_y + 4, 72, height - 4), c)
    _draw_bevel_box(draw, (80, tb_y + 4, 210, height - 4), c, sunken=True, fill=c["bevelLight"])
    _draw_bevel_box(draw, (216, tb_y + 4, 340, height - 4), c)
    _draw_bevel_box(draw, (width - 96, tb_y + 4, width - 4, height - 4), c, sunken=True, fill=c["face"])

    return img


def generate_lookandfeel(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    theme_id = meta["id"]
    lnf_id = meta["lookAndFeelId"]
    pkg_dir = ensure_dir(out_root / "plasma" / "look-and-feel" / lnf_id)

    metadata = {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": meta["author"]}],
            "Category": "",
            "Description": meta["description"],
            "Id": lnf_id,
            "License": meta["license"],
            "Name": meta["displayName"],
            "Version": meta["version"],
        },
        "Keywords": "Desktop;Workspace;Appearance;Look and Feel;Retro;Windows 2000;Classic;",
        "X-Plasma-APIVersion": "2",
    }
    write_json(pkg_dir / "metadata.json", metadata)

    defaults = f"""[kdeglobals][General]
ColorScheme={theme_id}
font=Liberation Sans,9,-1,5,50,0,0,0,0,0
fixed=Liberation Mono,9,-1,5,50,0,0,0,0,0
menuFont=Liberation Sans,9,-1,5,50,0,0,0,0,0
toolBarFont=Liberation Sans,9,-1,5,50,0,0,0,0,0
smallestReadableFont=Liberation Sans,8,-1,5,50,0,0,0,0,0

[kdeglobals][WM]
activeFont=Liberation Sans,9,-1,5,75,0,0,0,0,0

[kdeglobals][Icons]
Theme={theme_id}

[kdeglobals][KDE]
ShowIconsOnPushButtons=false

[kcminputrc][Mouse]
cursorTheme={theme_id}-Cursors
cursorSize=24

[plasmarc][Theme]
name={theme_id}

[Wallpaper]
Image={theme_id}-Blue

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae.v2
theme=__aurorae__svg__{theme_id}

[kwinrc][TabBox]
LayoutName=plasma2000

[ksplashrc][KSplash]
Engine=KSplashQML
Theme={lnf_id}

[kscreenlockerrc][Greeter]
Theme={lnf_id}

[kdeglobals][Sounds]
Theme={theme_id}
"""
    write_text(pkg_dir / "contents" / "defaults", defaults)

    layout_js = """// Plasma2000 classic docked bottom Windows 2000 taskbar layout
var panel = new Panel();
panel.location = "bottom";
panel.height = 32;
panel.floating = false;
panel.alignment = "left";
panel.hiding = "none";

// Classic Windows 2000 Start Button & Start Menu with vertical banner + rebar divider
panel.addWidget("org.plasma2000.startmenu");

// Classic Windows 2000 Quick Launch bar + second rebar divider
panel.addWidget("org.plasma2000.quicklaunch");

// Traditional labeled taskbar (icon + window title, raised/sunken Win2000 buttons)
var tasks = panel.addWidget("org.kde.plasma.taskmanager");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("groupingStrategy", 0);
tasks.writeConfig("launchers", []);

// Right side: sunken tray well wrapper + compact system tray + small Win2000 digital clock
panel.addWidget("org.plasma2000.traydivider");
var tray = panel.addWidget("org.kde.plasma.systemtray");
tray.currentConfigGroup = ["General"];
tray.writeConfig("iconSpacing", 0);
tray.writeConfig("scaleIconsToFit", false);

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", false);
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Liberation Sans");
clock.writeConfig("fontSize", 9);
clock.writeConfig("fontWeight", 400);

// Set classic Plasma2000 Slate Blue wallpaper on all desktops
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
    desktopsArray[j].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktopsArray[j].writeConfig("Image", "Plasma2000-Blue");
}
"""
    write_text(pkg_dir / "contents" / "layouts" / "org.kde.plasma.desktop-layout.js", layout_js)

    previews_dir = ensure_dir(pkg_dir / "contents" / "previews")
    _render_preview(tokens, 640, 400).save(previews_dir / "preview.png", format="PNG", optimize=True)
    _render_preview(tokens, 1280, 720).save(previews_dir / "fullscreenpreview.png", format="PNG", optimize=True)

    return pkg_dir
