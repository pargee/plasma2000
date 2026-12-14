"""Generate the Plasma2000 Aurorae window decoration theme (Plasma 6 / Aurorae v2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, svg_doc, write_text


def _rect(x: int, y: int, w: int, h: int, fill: str, extra: str = "") -> str:
    attrs = f" {extra}" if extra else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" shape-rendering="crispEdges"{attrs}/>'


def _bevel_button_svg(
    glyph_rects: list[tuple[int, int, int, int]],
    c: dict[str, str],
    w: int = 20,
    h: int = 18,
    left_spacer: int = 0,
) -> str:
    """Build an Aurorae button SVG with active, hover, pressed, deactivated, and inactive states.

    When left_spacer > 0 (used for Close button with ButtonSpacing=0), an invisible left margin
    is baked into the group bounding box so Minimize+Maximize touch with 0px gap while Close sits
    at the authentic Windows 2000 2px offset to their right.
    """
    total_w = w + left_spacer
    stride = total_w + 8
    # Lay out states cleanly in a row with gaps so KSvg reads exact bounding boxes
    state_names = [
        ("active-center", "raised", c["face"], c["text"], 0),
        ("hover-center", "raised", c["faceHover"], c["text"], 0),
        ("pressed-center", "sunken", c["facePressed"], c["text"], 1),
        ("deactivated-center", "raised", c["face"], c["textDisabled"], 0),
        ("inactive-center", "raised", c["face"], c["text"], 0),
        ("hover-inactive-center", "raised", c["faceHover"], c["text"], 0),
        ("pressed-inactive-center", "sunken", c["facePressed"], c["text"], 1),
        ("deactivated-inactive-center", "raised", c["face"], c["textDisabled"], 0),
    ]

    groups: list[str] = []
    for idx, (elem_id, style, face_col, glyph_col, shift) in enumerate(state_names):
        ox = idx * stride
        bx = ox + left_spacer
        parts: list[str] = []
        if left_spacer > 0:
            # Transparent full-slot bounding box preserves exact left_spacer offset in KSvg
            parts.append(f'<rect x="{ox}" y="0" width="{total_w}" height="{h}" fill="none"/>')
        if style == "raised":
            # Authentic Win2000 raised button bevel:
            # outer top/left: #FFFFFF, outer bottom/right: #404040
            # inner top/left: #ECE9E2, inner bottom/right: #808080
            parts.append(_rect(bx, 0, w, h, c["bevelDark"]))
            parts.append(_rect(bx, 0, w - 1, h - 1, c["bevelHighlight"]))
            parts.append(_rect(bx + 1, 1, w - 2, h - 2, c["bevelShadow"]))
            parts.append(_rect(bx + 1, 1, w - 3, h - 3, c["bevelLight"]))
            parts.append(_rect(bx + 2, 2, w - 4, h - 4, face_col))
        else:
            # Sunken pressed button bevel
            parts.append(_rect(bx, 0, w, h, c["bevelHighlight"]))
            parts.append(_rect(bx, 0, w - 1, h - 1, c["bevelDark"]))
            parts.append(_rect(bx + 1, 1, w - 2, h - 2, c["bevelLight"]))
            parts.append(_rect(bx + 1, 1, w - 3, h - 3, c["bevelShadow"]))
            parts.append(_rect(bx + 2, 2, w - 4, h - 4, face_col))

        # Disabled etched white drop-highlight
        if elem_id.startswith("deactivated"):
            for gx, gy, gw, gh in glyph_rects:
                parts.append(_rect(bx + gx + 1, gy + 1, gw, gh, c["bevelHighlight"]))

        for gx, gy, gw, gh in glyph_rects:
            parts.append(_rect(bx + gx + shift, gy + shift, gw, gh, glyph_col))

        inner = "\n    ".join(parts)
        groups.append(f'  <g id="{elem_id}">\n    {inner}\n  </g>')

    return svg_doc(len(state_names) * stride, h, "\n".join(groups))


def _glyph_close() -> list[tuple[int, int, int, int]]:
    """Crisp classic Win2000 2px-thick diagonal X centered in 20x18."""
    # Center around x=6..13 (8px wide), y=5..12 (8px tall)
    rects: list[tuple[int, int, int, int]] = []
    for i in range(8):
        rects.append((5 + i, 5 + i, 2, 1))
        rects.append((13 - i, 5 + i, 2, 1))
    return rects


def _glyph_minimize() -> list[tuple[int, int, int, int]]:
    """Classic bottom bar minimize glyph."""
    return [(5, 11, 8, 2)]


def _glyph_maximize() -> list[tuple[int, int, int, int]]:
    """Classic single window box with 2px thick titlebar."""
    return [
        (5, 4, 10, 2),   # top thick bar
        (5, 6, 1, 7),    # left edge
        (14, 6, 1, 7),   # right edge
        (5, 13, 10, 1),  # bottom edge
    ]


def _glyph_restore() -> list[tuple[int, int, int, int]]:
    """Classic overlapping double-window restore glyph."""
    return [
        # Back window (top-right)
        (8, 3, 7, 2),
        (8, 5, 1, 2),
        (14, 5, 1, 5),
        (12, 9, 3, 1),
        # Front window (bottom-left)
        (5, 6, 7, 2),
        (5, 8, 1, 5),
        (11, 8, 1, 5),
        (5, 13, 7, 1),
    ]


def _glyph_keepabove() -> list[tuple[int, int, int, int]]:
    """Crisp upward chevron / pin."""
    return [
        (9, 5, 2, 1),
        (8, 6, 4, 1),
        (7, 7, 6, 1),
        (6, 8, 8, 1),
        (6, 11, 8, 2),
    ]


def _glyph_keepbelow() -> list[tuple[int, int, int, int]]:
    """Crisp downward chevron."""
    return [
        (6, 5, 8, 2),
        (6, 9, 8, 1),
        (7, 10, 6, 1),
        (8, 11, 4, 1),
        (9, 12, 2, 1),
    ]


def _glyph_alldesktops() -> list[tuple[int, int, int, int]]:
    """Classic pushpin / dot-in-frame glyph."""
    return [
        (7, 5, 6, 2),
        (8, 7, 4, 2),
        (9, 9, 2, 4),
    ]


def _glyph_shade() -> list[tuple[int, int, int, int]]:
    """Classic roll-up top bar."""
    return [
        (5, 5, 10, 2),
        (5, 8, 10, 1),
    ]


def _glyph_help() -> list[tuple[int, int, int, int]]:
    """Classic Win2000 pixel question mark."""
    return [
        (7, 4, 6, 1),
        (6, 5, 2, 2),
        (11, 5, 2, 2),
        (10, 7, 2, 1),
        (9, 8, 2, 2),
        (9, 11, 2, 2),
    ]


def _glyph_appmenu() -> list[tuple[int, int, int, int]]:
    """Crisp 3-line classic menu glyph."""
    return [
        (5, 5, 10, 1),
        (5, 8, 10, 1),
        (5, 11, 10, 1),
    ]


def _build_decoration_svg(c: dict[str, str]) -> str:
    """Build Aurorae decoration.svg with active, inactive, maximized, and maximized-inactive frames."""
    # Geometry:
    # BorderLeft=4, BorderRight=4, BorderBottom=4, BorderTop=28
    # Titlebar inside top border: y=4..25 (height=22), silver top padding y=2..3, bottom padding y=26..27
    defs = f"""    <linearGradient id="titleActiveGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c["titleActiveStart"]}"/>
      <stop offset="100%" stop-color="{c["titleActiveEnd"]}"/>
    </linearGradient>
    <linearGradient id="titleInactiveGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c["titleInactiveStart"]}"/>
      <stop offset="100%" stop-color="{c["titleInactiveEnd"]}"/>
    </linearGradient>"""

    def frame_block(prefix: str, ox: int, oy: int, title_fill: str) -> str:
        # High-resolution 1600px wide titlebar center eliminates vertical gradient banding on wide 4K windows!
        L, CW, R = 4, 1600, 4
        T, CH, B = 28, 40, 4
        x0, x1, x2 = ox, ox + L, ox + L + CW
        y0, y1, y2 = oy, oy + T, oy + T + CH

        lines: list[str] = []

        # topleft (4x28): authentic outer frame bevel (#DFDFDF outer, #FFFFFF inner, #C0C0C0 inside)
        lines.append(f'  <g id="{prefix}-topleft">')
        lines.append("    " + _rect(x0, y0, L, T, c["face"]))
        lines.append("    " + _rect(x0, y0, L, 1, c["bevelLight"]))
        lines.append("    " + _rect(x0, y0, 1, T, c["bevelLight"]))
        lines.append("    " + _rect(x0 + 1, y0 + 1, L - 1, 1, c["bevelHighlight"]))
        lines.append("    " + _rect(x0 + 1, y0 + 1, 1, T - 1, c["bevelHighlight"]))
        lines.append("  </g>")

        # top (1600x28): outer top bevel + 2px putty + smooth 22px titlebar gradient + 2px putty
        lines.append(f'  <g id="{prefix}-top">')
        lines.append("    " + _rect(x1, y0, CW, T, c["face"]))
        lines.append("    " + _rect(x1, y0, CW, 1, c["bevelLight"]))
        lines.append("    " + _rect(x1, y0 + 1, CW, 1, c["bevelHighlight"]))
        lines.append(f'    <rect x="{x1}" y="{y0 + 4}" width="{CW}" height="22" fill="{title_fill}"/>')
        lines.append("  </g>")

        # topright (4x28): outer right bevel (#000000 outer, #808080 inner) + mitered top corner
        lines.append(f'  <g id="{prefix}-topright">')
        lines.append("    " + _rect(x2, y0, R, T, c["face"]))
        lines.append("    " + _rect(x2, y0, R - 1, 1, c["bevelLight"]))
        lines.append("    " + _rect(x2, y0 + 1, R - 2, 1, c["bevelHighlight"]))
        lines.append("    " + _rect(x2 + R - 2, y0 + 1, 1, T - 1, c["bevelShadow"]))
        lines.append("    " + _rect(x2 + R - 1, y0, 1, T, c["bevelDark"]))
        lines.append("  </g>")

        # left (4x40)
        lines.append(f'  <g id="{prefix}-left">')
        lines.append("    " + _rect(x0, y1, L, CH, c["face"]))
        lines.append("    " + _rect(x0, y1, 1, CH, c["bevelLight"]))
        lines.append("    " + _rect(x0 + 1, y1, 1, CH, c["bevelHighlight"]))
        lines.append("  </g>")

        # center (100x40)
        lines.append(f'  <g id="{prefix}-center">')
        lines.append("    " + _rect(x1, y1, CW, CH, c["face"]))
        lines.append("  </g>")

        # right (4x40)
        lines.append(f'  <g id="{prefix}-right">')
        lines.append("    " + _rect(x2, y1, R, CH, c["face"]))
        lines.append("    " + _rect(x2 + R - 2, y1, 1, CH, c["bevelShadow"]))
        lines.append("    " + _rect(x2 + R - 1, y1, 1, CH, c["bevelDark"]))
        lines.append("  </g>")

        # bottomleft (4x4)
        lines.append(f'  <g id="{prefix}-bottomleft">')
        lines.append("    " + _rect(x0, y2, L, B, c["face"]))
        lines.append("    " + _rect(x0, y2, 1, B - 1, c["bevelLight"]))
        lines.append("    " + _rect(x0 + 1, y2, 1, B - 2, c["bevelHighlight"]))
        lines.append("    " + _rect(x0 + 1, y2 + B - 2, L - 1, 1, c["bevelShadow"]))
        lines.append("    " + _rect(x0, y2 + B - 1, L, 1, c["bevelDark"]))
        lines.append("  </g>")

        # bottom (100x4)
        lines.append(f'  <g id="{prefix}-bottom">')
        lines.append("    " + _rect(x1, y2, CW, B, c["face"]))
        lines.append("    " + _rect(x1, y2 + B - 2, CW, 1, c["bevelShadow"]))
        lines.append("    " + _rect(x1, y2 + B - 1, CW, 1, c["bevelDark"]))
        lines.append("  </g>")

        # bottomright (4x4)
        lines.append(f'  <g id="{prefix}-bottomright">')
        lines.append("    " + _rect(x2, y2, R, B, c["face"]))
        lines.append("    " + _rect(x2, y2 + B - 2, R - 1, 1, c["bevelShadow"]))
        lines.append("    " + _rect(x2 + R - 2, y2, 1, B - 1, c["bevelShadow"]))
        lines.append("    " + _rect(x2, y2 + B - 1, R, 1, c["bevelDark"]))
        lines.append("    " + _rect(x2 + R - 1, y2, 1, B, c["bevelDark"]))
        lines.append("  </g>")

        return "\n".join(lines)

    def maximized_block(prefix: str, ox: int, oy: int, title_fill: str) -> str:
        # Full-bleed maximized titlebar (1600px wide for silky smooth gradient, height=24)
        return "\n".join([
            f'  <g id="{prefix}-center">',
            f'    <rect x="{ox}" y="{oy}" width="1600" height="22" fill="{title_fill}"/>',
            "    " + _rect(ox, oy + 22, 1600, 1, c["face"]),
            "    " + _rect(ox, oy + 23, 1600, 1, c["bevelShadow"]),
            "  </g>",
        ])

    hints = "\n".join([
        '  <rect id="hint-stretch-borders" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
        '  <rect id="decoration-hint-stretch-borders" x="4" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
        '  <rect id="decoration-inactive-hint-stretch-borders" x="8" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ])

    body = "\n\n".join([
        frame_block("decoration", 10, 10, "url(#titleActiveGrad)"),
        frame_block("decoration-inactive", 1640, 10, "url(#titleInactiveGrad)"),
        maximized_block("decoration-maximized", 10, 100, "url(#titleActiveGrad)"),
        maximized_block("decoration-maximized-inactive", 1640, 100, "url(#titleInactiveGrad)"),
        hints,
    ])
    return svg_doc(3270, 140, body, defs=defs)


def generate_aurorae(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    theme_id = meta["id"]
    theme_dir = ensure_dir(out_root / "aurorae" / "themes" / theme_id)

    # 1. metadata.desktop (required by Aurorae v2 in Plasma 6.8)
    metadata_desktop = f"""[Desktop Entry]
Name={meta["displayName"]}
Comment={meta["description"]}

X-KDE-PluginInfo-Author={meta["author"]}
X-KDE-PluginInfo-Email=
X-KDE-PluginInfo-Name={theme_id}
X-KDE-PluginInfo-Version={meta["version"]}
X-KDE-PluginInfo-License={meta["license"]}
X-KDE-PluginInfo-EnabledByDefault=true
"""
    write_text(theme_dir / "metadata.desktop", metadata_desktop)

    # 2. Plasma2000rc (exact Aurorae layout & color config)
    rc_content = f"""[General]
ActiveTextColor={c["titleActiveText"]}
InactiveTextColor={c["titleInactiveText"]}
UseTextShadow=false
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=0
Shadow=false
DecorationPosition=0

[Layout]
BorderLeft=4
BorderRight=4
BorderBottom=4
BorderTop=28
BorderLeftMaximized=0
BorderRightMaximized=0
BorderBottomMaximized=0
BorderTopMaximized=24

TitleEdgeTop=4
TitleEdgeBottom=2
TitleEdgeLeft=6
TitleEdgeRight=6
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=2
TitleEdgeLeftMaximized=4
TitleEdgeRightMaximized=4

TitleBorderLeft=6
TitleBorderRight=6
TitleHeight=22

ButtonWidth=20
ButtonWidthMinimize=20
ButtonWidthMaximizeRestore=20
ButtonWidthClose=22
ButtonWidthAlldesktops=20
ButtonWidthKeepabove=20
ButtonWidthKeepbelow=20
ButtonWidthShade=20
ButtonWidthHelp=20
ButtonWidthMenu=18
ButtonWidthAppMenu=20
ButtonHeight=18
ButtonSpacing=0
ButtonMarginTop=2
ButtonMarginTopMaximized=2
ExplicitButtonSpacer=6

PaddingLeft=0
PaddingRight=0
PaddingTop=0
PaddingBottom=0
"""
    write_text(theme_dir / f"{theme_id}rc", rc_content)

    # 3. Decoration frame SVG
    write_text(theme_dir / "decoration.svg", _build_decoration_svg(c))

    # 4. Crisp Win2000 titlebar button SVGs
    buttons = {
        "close.svg": _glyph_close(),
        "minimize.svg": _glyph_minimize(),
        "maximize.svg": _glyph_maximize(),
        "restore.svg": _glyph_restore(),
        "keepabove.svg": _glyph_keepabove(),
        "keepbelow.svg": _glyph_keepbelow(),
        "alldesktops.svg": _glyph_alldesktops(),
        "shade.svg": _glyph_shade(),
        "help.svg": _glyph_help(),
        "appmenu.svg": _glyph_appmenu(),
    }
    for filename, glyph in buttons.items():
        spacer = 2 if filename == "close.svg" else 0
        write_text(theme_dir / filename, _bevel_button_svg(glyph, c, left_spacer=spacer))

    return theme_dir
