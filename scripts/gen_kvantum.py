"""Generate the Plasma2000 Kvantum Qt6 widget theme with exact Kvantum 9-slice SVG elements."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, svg_doc, write_text


def _r(x: int, y: int, w: int, h: int, fill: str, extra: str = "") -> str:
    attrs = f" {extra}" if extra else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" shape-rendering="crispEdges"{attrs}/>'


def _kv_9slice(
    elem_id: str,
    ox: int,
    oy: int,
    fill: str,
    otl: str,
    obr: str,
    itl: str | None = None,
    ibr: str | None = None,
    *,
    cw: int = 16,
    ch: int = 16,
    border: int = 2,
) -> str:
    """Emit all 9 separate Kvantum SVG element IDs so borders NEVER stretch."""
    b = border
    x0, x1, x2 = ox, ox + b, ox + b + cw
    y0, y1, y2 = oy, oy + b, oy + b + ch
    has_inner = itl is not None and ibr is not None and b >= 2
    out: list[str] = []

    def g(suffix: str, rects: list[str]) -> None:
        gid = f"{elem_id}-{suffix}" if suffix else elem_id
        out.append(f'  <g id="{gid}">\n    ' + "\n    ".join(rects) + "\n  </g>")

    # Interior center (ID = elem_id)
    g("", [_r(x1, y1, cw, ch, fill)])

    # topleft (b x b)
    tl = [_r(x0, y0, b, b, fill), _r(x0, y0, b, 1, otl), _r(x0, y0, 1, b, otl)]
    if has_inner:
        tl += [_r(x0 + 1, y0 + 1, b - 1, 1, itl), _r(x0 + 1, y0 + 1, 1, b - 1, itl)]
    g("topleft", tl)

    # top (cw x b)
    tp = [_r(x1, y0, cw, b, fill), _r(x1, y0, cw, 1, otl)]
    if has_inner:
        tp.append(_r(x1, y0 + 1, cw, 1, itl))
    g("top", tp)

    # topright (b x b)
    tr = [_r(x2, y0, b, b, fill), _r(x2, y0, b - 1, 1, otl), _r(x2 + b - 1, y0, 1, b, obr)]
    if has_inner:
        tr += [_r(x2, y0 + 1, b - 2, 1, itl), _r(x2 + b - 2, y0 + 1, 1, b - 1, ibr)]
    g("topright", tr)

    # left (b x ch)
    lf = [_r(x0, y1, b, ch, fill), _r(x0, y1, 1, ch, otl)]
    if has_inner:
        lf.append(_r(x0 + 1, y1, 1, ch, itl))
    g("left", lf)

    # right (b x ch)
    rg = [_r(x2, y1, b, ch, fill), _r(x2 + b - 1, y1, 1, ch, obr)]
    if has_inner:
        rg.append(_r(x2 + b - 2, y1, 1, ch, ibr))
    g("right", rg)

    # bottomleft (b x b)
    bl = [_r(x0, y2, b, b, fill), _r(x0, y2, 1, b - 1, otl), _r(x0, y2 + b - 1, b, 1, obr)]
    if has_inner:
        bl += [_r(x0 + 1, y2, 1, b - 2, itl), _r(x0 + 1, y2 + b - 2, b - 1, 1, ibr)]
    g("bottomleft", bl)

    # bottom (cw x b)
    bt = [_r(x1, y2, cw, b, fill), _r(x1, y2 + b - 1, cw, 1, obr)]
    if has_inner:
        bt.append(_r(x1, y2 + b - 2, cw, 1, ibr))
    g("bottom", bt)

    # bottomright (b x b)
    br = [
        _r(x2, y2, b, b, fill),
        _r(x2, y2 + b - 1, b, 1, obr),
        _r(x2 + b - 1, y2, 1, b, obr),
    ]
    if has_inner:
        br += [_r(x2, y2 + b - 2, b - 1, 1, ibr), _r(x2 + b - 2, y2, 1, b - 1, ibr)]
    g("bottomright", br)

    return "\n".join(out)


def _kv_solid_9slice(elem_id: str, ox: int, oy: int, fill: str, border_col: str, border: int = 1) -> str:
    return _kv_9slice(elem_id, ox, oy, fill, border_col, border_col, None, None, cw=16, ch=16, border=border)


def _arrow_svg(elem_id: str, x: int, y: int, direction: str, color: str, *, box_size: int = 12) -> str:
    """Crisp pixel-art triangle arrow centered in a box_size x box_size frame."""
    rects: list[str] = [f'<rect x="{x}" y="{y}" width="{box_size}" height="{box_size}" fill="none"/>']
    cx, cy = x + box_size // 2, y + box_size // 2
    if direction == "up":
        for row in range(4):
            rects.append(_r(cx - row, cy - 2 + row, 2 * row + 1, 1, color))
    elif direction == "down":
        for row in range(4):
            rects.append(_r(cx - (3 - row), cy - 1 + row, 2 * (3 - row) + 1, 1, color))
    elif direction == "left":
        for col in range(4):
            rects.append(_r(cx - 2 + col, cy - col, 1, 2 * col + 1, color))
    elif direction == "right":
        for col in range(4):
            rects.append(_r(cx - 1 + col, cy - (3 - col), 1, 2 * (3 - col) + 1, color))
    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(rects) + "\n  </g>"


def _scrollbar_arrow_btn_svg(
    elem_id: str,
    x: int,
    y: int,
    direction: str,
    c: dict[str, str],
    state: str,
    *,
    size: int = 16,
) -> str:
    """Opaque 16x16 raised 3D Windows 2000 scrollbar arrow button (eliminates white/black bleed!)."""
    pressed = state == "pressed"
    disabled = state == "disabled"
    face = c["facePressed"] if pressed else (c["faceHover"] if state == "focused" else c["face"])
    glyph_col = c["textDisabled"] if disabled else c["text"]
    shift = 1 if pressed else 0

    parts: list[str] = []
    if pressed:
        # Authentic Win2000 pressed scrollbar button: flat 1px #808080 inset border
        parts.append(_r(x, y, size, size, c["bevelShadow"]))
        parts.append(_r(x + 1, y + 1, size - 2, size - 2, face))
    else:
        # Authentic Win2000 raised 2px 3D button bevel
        parts.append(_r(x, y, size, size, c["bevelDark"]))
        parts.append(_r(x, y, size - 1, size - 1, c["bevelLight"]))
        parts.append(_r(x + 1, y + 1, size - 2, size - 2, c["bevelShadow"]))
        parts.append(_r(x + 1, y + 1, size - 3, size - 3, c["bevelHighlight"]))
        parts.append(_r(x + 2, y + 2, size - 4, size - 4, face))

    def tri_rects(ox: int, oy: int, col: str) -> list[str]:
        cx, cy = ox + size // 2, oy + size // 2
        out: list[str] = []
        if direction == "up":
            for row in range(4):
                out.append(_r(cx - row, cy - 2 + row, 2 * row + 1, 1, col))
        elif direction == "down":
            for row in range(4):
                out.append(_r(cx - (3 - row), cy - 1 + row, 2 * (3 - row) + 1, 1, col))
        elif direction == "left":
            for col_i in range(4):
                out.append(_r(cx - 2 + col_i, cy - col_i, 1, 2 * col_i + 1, col))
        elif direction == "right":
            for col_i in range(4):
                out.append(_r(cx - 1 + col_i, cy - (3 - col_i), 1, 2 * (3 - col_i) + 1, col))
        return out

    if disabled:
        parts += tri_rects(x + 1, y + 1, c["bevelHighlight"])
    parts += tri_rects(x + shift, y + shift, glyph_col)

    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(parts) + "\n  </g>"


def _slider_thumb_svg(elem_id: str, x: int, y: int, c: dict[str, str], face: str, pressed: bool = False) -> str:
    """Authentic Windows 2000 11x20 pointed-pentagon raised 3D slider thumb."""
    tl_o = c["bevelDark"] if pressed else c["bevelHighlight"]
    tl_i = c["bevelShadow"] if pressed else c["bevelLight"]
    br_o = c["bevelHighlight"] if pressed else c["bevelDark"]
    br_i = c["bevelLight"] if pressed else c["bevelShadow"]
    parts = [
        f'<rect x="{x}" y="{y}" width="11" height="20" fill="none"/>',
        # Upper rectangle body (11x14)
        _r(x, y, 11, 14, face),
        _r(x, y, 10, 1, tl_o),
        _r(x, y, 1, 14, tl_o),
        _r(x + 1, y + 1, 8, 1, tl_i),
        _r(x + 1, y + 1, 1, 13, tl_i),
        _r(x + 9, y + 1, 1, 13, br_i),
        _r(x + 10, y, 1, 14, br_o),
        # Lower pointed pentagon tip (rows y+14..y+19)
        _r(x + 1, y + 14, 9, 1, face),
        _r(x + 2, y + 15, 7, 1, face),
        _r(x + 3, y + 16, 5, 1, face),
        _r(x + 4, y + 17, 3, 1, face),
        _r(x + 5, y + 18, 1, 1, face),
        # Left diagonal highlight
        _r(x + 1, y + 14, 1, 1, tl_o),
        _r(x + 2, y + 15, 1, 1, tl_o),
        _r(x + 3, y + 16, 1, 1, tl_o),
        _r(x + 4, y + 17, 1, 1, tl_o),
        _r(x + 2, y + 14, 1, 1, tl_i),
        _r(x + 3, y + 15, 1, 1, tl_i),
        _r(x + 4, y + 16, 1, 1, tl_i),
        # Right diagonal shadow + dark outer edge
        _r(x + 8, y + 14, 1, 1, br_i),
        _r(x + 7, y + 15, 1, 1, br_i),
        _r(x + 6, y + 16, 1, 1, br_i),
        _r(x + 5, y + 17, 1, 1, br_i),
        _r(x + 9, y + 14, 1, 1, br_o),
        _r(x + 8, y + 15, 1, 1, br_o),
        _r(x + 7, y + 16, 1, 1, br_o),
        _r(x + 6, y + 17, 1, 1, br_o),
        _r(x + 5, y + 18, 1, 1, br_o),
    ]
    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(parts) + "\n  </g>"


def _checkbox_svg(elem_id: str, x: int, y: int, c: dict[str, str], checked: str = "none", pressed: bool = False, disabled: bool = False) -> str:
    """Crisp 13x13 Win2000 sunken checkbox."""
    bg = c["face"] if (pressed or disabled) else c["viewBg"]
    glyph = c["textDisabled"] if disabled else c["text"]
    parts = [
        _r(x, y, 13, 13, c["bevelHighlight"]),
        _r(x, y, 12, 12, c["bevelShadow"]),
        _r(x + 1, y + 1, 11, 11, c["bevelLight"]),
        _r(x + 1, y + 1, 10, 10, c["bevelDark"]),
        _r(x + 2, y + 2, 9, 9, bg),
    ]
    if checked == "checked":
        pts = [(3, 6), (3, 7), (4, 7), (4, 8), (5, 8), (5, 9), (6, 7), (6, 8), (7, 6), (7, 7), (8, 5), (8, 6), (9, 4), (9, 5)]
        for px, py in pts:
            parts.append(_r(x + px, y + py, 1, 1, glyph))
    elif checked == "tristate":
        parts.append(_r(x + 4, y + 4, 5, 5, c["bevelShadow"]))
    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(parts) + "\n  </g>"


def _radio_svg(elem_id: str, x: int, y: int, c: dict[str, str], checked: bool = False, pressed: bool = False, disabled: bool = False) -> str:
    """Crisp 13x13 Win2000 sunken pixel-art radio button."""
    bg = c["face"] if (pressed or disabled) else c["viewBg"]
    dot = c["textDisabled"] if disabled else c["text"]
    parts = [
        f'<rect x="{x}" y="{y}" width="13" height="13" fill="none"/>',
        # Outer bevel ring
        _r(x + 4, y + 0, 5, 1, c["bevelShadow"]),
        _r(x + 2, y + 1, 2, 1, c["bevelShadow"]),
        _r(x + 9, y + 1, 2, 1, c["bevelShadow"]),
        _r(x + 1, y + 2, 1, 2, c["bevelShadow"]),
        _r(x + 0, y + 4, 1, 5, c["bevelShadow"]),
        _r(x + 1, y + 9, 1, 2, c["bevelShadow"]),
        _r(x + 11, y + 2, 1, 2, c["bevelHighlight"]),
        _r(x + 12, y + 4, 1, 5, c["bevelHighlight"]),
        _r(x + 11, y + 9, 1, 2, c["bevelHighlight"]),
        _r(x + 9, y + 11, 2, 1, c["bevelHighlight"]),
        _r(x + 2, y + 11, 2, 1, c["bevelHighlight"]),
        _r(x + 4, y + 12, 5, 1, c["bevelHighlight"]),
        # Inner bevel ring
        _r(x + 4, y + 1, 5, 1, c["bevelDark"]),
        _r(x + 2, y + 2, 2, 1, c["bevelDark"]),
        _r(x + 1, y + 4, 1, 5, c["bevelDark"]),
        _r(x + 10, y + 2, 1, 2, c["bevelLight"]),
        _r(x + 11, y + 4, 1, 5, c["bevelLight"]),
        _r(x + 9, y + 10, 2, 1, c["bevelLight"]),
        _r(x + 4, y + 11, 5, 1, c["bevelLight"]),
        # Interior circle fill
        _r(x + 2, y + 3, 9, 7, bg),
        _r(x + 3, y + 2, 7, 9, bg),
    ]
    if checked:
        parts += [
            _r(x + 5, y + 4, 3, 5, dot),
            _r(x + 4, y + 5, 5, 3, dot),
        ]
    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(parts) + "\n  </g>"


def _tree_expander(elem_id: str, x: int, y: int, c: dict[str, str], expanded: bool) -> str:
    """Classic Win2000 9x9 [+] / [-] tree expander box."""
    parts = [
        f'<rect x="{x}" y="{y}" width="11" height="11" fill="none"/>',
        _r(x + 1, y + 1, 9, 9, c["bevelShadow"]),
        _r(x + 2, y + 2, 7, 7, c["viewBg"]),
        _r(x + 3, y + 5, 5, 1, c["text"]),
    ]
    if not expanded:
        parts.append(_r(x + 5, y + 3, 1, 5, c["text"]))
    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(parts) + "\n  </g>"


def _resize_grip_svg(elem_id: str, x: int, y: int, c: dict[str, str]) -> str:
    """Authentic Windows 2000 13x13 diagonal 3-row raised-dot status-bar resize grip."""
    parts = [f'<rect x="{x}" y="{y}" width="13" height="13" fill="none"/>']
    # 3 classic diagonal dot lines in bottom-right corner (each dot: 1px #FFFFFF TL + 1px #808080 BR)
    dots = [
        # Longest diagonal (3 dots)
        (9, 1), (5, 5), (1, 9),
        # Middle diagonal (2 dots)
        (9, 5), (5, 9),
        # Corner dot (1 dot)
        (9, 9),
    ]
    for dx, dy in dots:
        parts.append(_r(x + dx, y + dy, 2, 2, c["bevelHighlight"]))
        parts.append(_r(x + dx + 1, y + dy + 1, 2, 2, c["bevelShadow"]))
    return f'  <g id="{elem_id}">\n    ' + "\n    ".join(parts) + "\n  </g>"


def _build_kvantum_svg(c: dict[str, str], *, itemview_toggled_bg: str | None = None) -> str:
    defs = f"""    <pattern id="win2000Dither" width="2" height="2" patternUnits="userSpaceOnUse">
      <rect x="0" y="0" width="2" height="2" fill="{c["ditherDark"]}"/>
      <rect x="0" y="0" width="1" height="1" fill="{c["ditherLight"]}"/>
      <rect x="1" y="1" width="1" height="1" fill="{c["ditherLight"]}"/>
    </pattern>
    <pattern id="win2000SubtleTrack" width="2" height="2" patternUnits="userSpaceOnUse">
      <rect x="0" y="0" width="2" height="2" fill="{c["face"]}"/>
      <rect x="0" y="0" width="1" height="1" fill="#F2F0EC"/>
      <rect x="1" y="1" width="1" height="1" fill="#F2F0EC"/>
    </pattern>"""

    elems: list[str] = []

    # Row 0 (y=10): Push Buttons (9-sliced, exact 2px bevel)
    elems.append(_kv_9slice("button-normal", 10, 10, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("button-focused", 40, 10, c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("button-pressed", 70, 10, c["facePressed"], c["bevelDark"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"]))
    elems.append(_kv_9slice("button-toggled", 100, 10, "url(#win2000SubtleTrack)", c["bevelDark"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"]))
    elems.append(_kv_9slice("button-disabled", 130, 10, c["face"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"], c["bevelShadow"]))

    # Tool buttons (flat normal -> 1px Win2000 bevel on hover/press)
    elems.append(_kv_solid_9slice("tbutton-normal", 160, 10, "none", "none", border=1))
    elems.append(_kv_9slice("tbutton-focused", 190, 10, c["face"], c["bevelHighlight"], c["bevelShadow"], None, None, border=1))
    elems.append(_kv_9slice("tbutton-pressed", 220, 10, c["facePressed"], c["bevelShadow"], c["bevelHighlight"], None, None, border=1))
    elems.append(_kv_9slice("tbutton-toggled", 250, 10, "url(#win2000SubtleTrack)", c["bevelShadow"], c["bevelHighlight"], None, None, border=1))
    elems.append(_kv_solid_9slice("tbutton-disabled", 280, 10, "none", "none", border=1))

    # Row 1 (y=46): LineEdit, ComboBox, GenericFrame (common), GroupBox
    elems.append(_kv_9slice("lineedit-normal", 10, 46, c["viewBg"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("lineedit-focused", 40, 46, c["viewBg"], c["focus"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("lineedit-disabled", 70, 46, c["face"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))

    elems.append(_kv_9slice("combo-normal", 100, 46, c["viewBg"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("combo-focused", 130, 46, c["viewBg"], c["focus"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("combo-pressed", 160, 46, c["viewBg"], c["focus"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("combo-toggled", 190, 46, c["viewBg"], c["focus"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("combo-disabled", 220, 46, c["face"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))

    # Authentic 2px sunken Win2000 viewport frame (transparent center so lists/views keep crisp white!)
    elems.append(_kv_9slice("common-normal", 250, 46, "none", c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], border=2))
    elems.append(_kv_9slice("common-focused", 340, 46, "none", c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], border=2))
    elems.append(_kv_9slice("groupbox-normal", 280, 46, c["face"], c["bevelShadow"], c["bevelHighlight"], c["bevelHighlight"], c["bevelShadow"]))
    # Etched top separator for StatusBar (2px etched #808080 / #FFFFFF top edge)
    elems.append(_kv_9slice("statusbar-normal", 310, 46, c["face"], c["bevelShadow"], c["face"], c["bevelHighlight"], c["face"], border=2))
    # Clean flat putty Splitter (replaces modern dotted splitter handle!)
    elems.append(_kv_solid_9slice("splitter-normal", 370, 46, c["face"], c["face"], border=1))
    elems.append(f'  <g id="splitter-grip-normal"><rect x="400" y="46" width="4" height="16" fill="{c["face"]}"/></g>')
    elems.append(f'  <g id="splitter-grip-focused"><rect x="408" y="46" width="4" height="16" fill="{c["faceHover"]}"/></g>')
    elems.append(f'  <g id="splitter-grip-pressed"><rect x="416" y="46" width="4" height="16" fill="{c["facePressed"]}"/></g>')
    # Authentic Windows 2000 3-diagonal-dot resize grip (fixes KCalc white corner triangle!)
    elems.append(_resize_grip_svg("resize-grip-normal", 428, 46, c))

    # Row 2 (y=82): Tabs, TabFrame, HeaderSection, ItemView (0px crisp square!)
    elems.append(_kv_9slice("tab-normal", 10, 82, c["faceAlt"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("tab-focused", 40, 82, c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("tab-toggled", 70, 82, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("tabframe-normal", 100, 82, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("tabBarFrame-normal", 130, 82, "none", c["bevelShadow"], c["bevelHighlight"], None, None, border=1))

    elems.append(_kv_9slice("header-normal", 160, 82, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("header-focused", 190, 82, c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("header-pressed", 220, 82, c["facePressed"], c["bevelShadow"], c["bevelShadow"], None, None, border=1))
    elems.append(_kv_9slice("header-toggled", 250, 82, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))

    # Dolphin / ListView / File Picker / System Settings items:
    # itemview-pressed = deep #0A246A Win2000 navy on active focus/click;
    # itemview-toggled = Win2000 cobalt-sky #548CD0 + 1px #0A246A border (guarantees high legibility
    # for BOTH white text in active sidebars AND black text in unfocused KFilePlacesView / Dolphin Places!)
    toggled_bg = itemview_toggled_bg if itemview_toggled_bg is not None else "#548CD0"
    elems.append(_kv_solid_9slice("itemview-normal", 280, 82, "none", "none", border=1))
    elems.append(_kv_solid_9slice("itemview-focused", 310, 82, c["hoverBg"], c["hoverBorder"], border=1))
    elems.append(_kv_solid_9slice("itemview-pressed", 340, 82, c["selectionBg"], c["selectionBg"], border=1))
    elems.append(_kv_solid_9slice("itemview-toggled", 370, 82, toggled_bg, c["selectionBg"], border=1))
    elems.append(_kv_solid_9slice("itemview-toggled-inactive", 400, 82, "#D4D0C8", c["bevelShadow"], border=1))
    elems.append(_kv_solid_9slice("itemview-pressed-inactive", 430, 82, "#D4D0C8", c["bevelShadow"], border=1))

    # Row 3 (y=118): Menu, MenuItem (normal/focused/pressed/toggled!), MenuBar, MenuBarItem, ToolTip, Dock, Window
    elems.append(_kv_9slice("menu-normal", 10, 118, c["face"], c["bevelLight"], c["bevelDark"], c["bevelHighlight"], c["bevelShadow"]))
    elems.append(_kv_solid_9slice("menuitem-normal", 40, 118, "none", "none", border=1))
    elems.append(_kv_solid_9slice("menuitem-focused", 70, 118, c["selectionBg"], c["selectionBg"], border=1))
    elems.append(_kv_solid_9slice("menuitem-pressed", 100, 118, c["selectionBg"], c["selectionBg"], border=1))
    elems.append(_kv_solid_9slice("menuitem-toggled", 370, 118, c["selectionBg"], c["selectionBg"], border=1))

    elems.append(_kv_9slice("menubar-normal", 130, 118, c["face"], c["face"], c["bevelHighlight"], c["face"], c["bevelShadow"]))
    elems.append(_kv_solid_9slice("menubaritem-normal", 160, 118, "none", "none", border=1))
    elems.append(_kv_9slice("menubaritem-focused", 190, 118, c["face"], c["bevelHighlight"], c["bevelShadow"], None, None, border=1))
    elems.append(_kv_solid_9slice("menubaritem-pressed", 220, 118, c["selectionBg"], c["selectionBg"], border=1))

    elems.append(_kv_solid_9slice("tooltip-normal", 250, 118, c["tooltipBg"], c["tooltipBorder"], border=1))
    elems.append(_kv_9slice("dock-normal", 280, 118, c["face"], c["bevelShadow"], c["bevelHighlight"], None, None, border=1))
    elems.append(_kv_solid_9slice("focus-normal", 310, 118, "none", c["bevelDark"], border=1))
    elems.append(f'  <g id="window-normal">{_r(340, 118, 20, 20, c["face"])}</g>')

    # Row 4 (y=154): ScrollbarSlider (+disabled), tiled ScrollbarGroove, Slider, pointed SliderCursor, segmented Progressbar
    elems.append(_kv_9slice("scrollbarslider-normal", 10, 154, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("scrollbarslider-focused", 40, 154, c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("scrollbarslider-pressed", 70, 154, c["facePressed"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]))
    elems.append(_kv_9slice("scrollbarslider-disabled", 340, 154, c["face"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"], c["bevelShadow"]))
    # Crisp 16x16 Win2000 50% checkerboard dither track (tiled via interior.x/y.patternsize=16!)
    elems.append(f'  <g id="groove-normal">{_r(100, 154, 16, 16, "url(#win2000Dither)")}</g>')

    elems.append(_kv_9slice("slider-normal", 126, 154, c["face"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_kv_9slice("slider-focused", 156, 154, c["selectionBg"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"]))
    elems.append(_slider_thumb_svg("slidercursor-normal", 186, 154, c, c["face"], pressed=False))
    elems.append(_slider_thumb_svg("slidercursor-focused", 206, 154, c, c["faceHover"], pressed=False))
    elems.append(_slider_thumb_svg("slidercursor-pressed", 226, 154, c, c["facePressed"], pressed=True))

    elems.append(_kv_9slice("progress-normal", 250, 154, c["face"], c["bevelShadow"], c["bevelHighlight"], None, None, border=1))
    # Authentic Windows 2000 segmented 8px cobalt blocks with 2px putty gaps (tiled via patternsize=10)
    elems.append(
        '  <g id="progress-pattern-normal">\n'
        f'    {_r(280, 154, 10, 16, c["face"])}\n'
        f'    {_r(280, 155, 8, 14, c["selectionBg"])}\n'
        '  </g>'
    )

    # Row 5 (y=194): Checkboxes (exact Kvantum naming: checkbox-normal, checkbox-checked-normal, checkbox-tristate-normal)
    cb_specs = [
        ("checkbox-normal", "none", False, False),
        ("checkbox-focused", "none", False, False),
        ("checkbox-pressed", "none", True, False),
        ("checkbox-disabled", "none", False, True),
        ("checkbox-checked-normal", "checked", False, False),
        ("checkbox-checked-focused", "checked", False, False),
        ("checkbox-checked-pressed", "checked", True, False),
        ("checkbox-checked-disabled", "checked", False, True),
        ("checkbox-tristate-normal", "tristate", False, False),
        ("checkbox-tristate-focused", "tristate", False, False),
        ("checkbox-tristate-pressed", "tristate", True, False),
        ("checkbox-tristate-disabled", "tristate", False, True),
    ]
    for idx, (cid, chk, prs, dis) in enumerate(cb_specs):
        elems.append(_checkbox_svg(cid, 10 + idx * 18, 194, c, checked=chk, pressed=prs, disabled=dis))

    # Row 6 (y=216): Radio Buttons (exact Kvantum naming: radio-normal, radio-checked-normal, etc.)
    rd_specs = [
        ("radio-normal", False, False, False),
        ("radio-focused", False, False, False),
        ("radio-pressed", False, True, False),
        ("radio-disabled", False, False, True),
        ("radio-checked-normal", True, False, False),
        ("radio-checked-focused", True, False, False),
        ("radio-checked-pressed", True, True, False),
        ("radio-checked-disabled", True, False, True),
    ]
    for idx, (rid, chk, prs, dis) in enumerate(rd_specs):
        elems.append(_radio_svg(rid, 10 + idx * 18, 216, c, checked=chk, pressed=prs, disabled=dis))

    # Tree expanders
    elems.append(_tree_expander("tree-normal", 180, 217, c, expanded=False))
    elems.append(_tree_expander("tree-focused", 196, 217, c, expanded=False))
    elems.append(_tree_expander("tree-toggled", 212, 217, c, expanded=True))
    elems.append(_tree_expander("tree-pressed", 228, 217, c, expanded=True))

    # Row 7 (y=240): Directional arrows for scrollbars, combos, spinboxes, menus, headers
    ax = 10
    for d in ["up", "down", "left", "right"]:
        for st, col in [("normal", c["text"]), ("focused", c["text"]), ("pressed", c["text"]), ("toggled", c["text"]), ("disabled", c["textDisabled"])]:
            elems.append(_arrow_svg(f"arrow-{d}-{st}", ax, 240, d, col))
            ax += 14

    # ComboBox dropdown arrow (carrow-*), Header sort arrows (harrow-*), SpinBox micro-arrows (spin-*)
    cx = 10
    for st, col in [("normal", c["text"]), ("focused", c["text"]), ("pressed", c["text"]), ("toggled", c["text"]), ("disabled", c["textDisabled"])]:
        elems.append(_arrow_svg(f"carrow-{st}", cx, 260, "down", col))
        elems.append(_arrow_svg(f"spin-up-{st}", cx + 90, 260, "up", col, box_size=10))
        elems.append(_arrow_svg(f"spin-down-{st}", cx + 170, 260, "down", col, box_size=10))
        elems.append(_arrow_svg(f"harrow-up-{st}", cx + 250, 260, "up", col, box_size=10))
        elems.append(_arrow_svg(f"harrow-down-{st}", cx + 330, 260, "down", col, box_size=10))
        cx += 14

    # Menu submenu arrows (marrow-*): black when idle, crisp WHITE when hovered/pressed on #0A246A navy!
    mx = 10
    for d in ["up", "down", "left", "right"]:
        for st, col in [
            ("normal", c["text"]),
            ("focused", c["selectionText"]),
            ("pressed", c["selectionText"]),
            ("toggled", c["selectionText"]),
            ("disabled", c["textDisabled"]),
        ]:
            elems.append(_arrow_svg(f"marrow-{d}-{st}", mx, 280, d, col))
            mx += 14

    # Row 9 (y=304): Opaque 16x16 raised 3D Win2000 scrollbar arrow buttons (sbarrow-*)
    sbx = 10
    for d in ["up", "down", "left", "right"]:
        for st in ["normal", "focused", "pressed", "toggled", "disabled"]:
            elems.append(_scrollbar_arrow_btn_svg(f"sbarrow-{d}-{st}", sbx, 304, d, c, st, size=16))
            sbx += 18

    return svg_doc(470, 330, "\n".join(elems), defs=defs)


def _build_kvconfig(tokens: dict[str, Any]) -> str:
    meta = tokens["meta"]
    c = tokens["colors"]
    return f"""[%General]
author={meta["author"]}
comment={meta["description"]}
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=true
attach_active_tab=true
mirror_doc_tabs=false
group_toolbar_buttons=false
toolbar_item_spacing=2
toolbar_interior_spacing=2
spread_progressbar=false
composite=true
translucent_windows=false
blurring=false
popup_blurring=false
animate_states=false
menu_shadow_depth=0
menu_separator_height=6
tooltip_shadow_depth=0
splitter_width=4
scroll_width=16
scroll_arrows=true
scroll_min_extent=28
slider_width=4
slider_handle_width=11
slider_handle_length=20
check_size=13
textless_progressbar=false
progressbar_thickness=16
menubar_mouse_tracking=true
toolbutton_style=0
click_behavior=0
vertical_spin_indicators=true
spin_button_width=16
fill_rubberband=false
merge_menubar_with_toolbar=false
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=22
combo_as_lineedit=false
combo_menu=true
hide_combo_checkboxes=true
combo_focus_rect=true
groupbox_top_label=true
inline_spin_indicators=true
joined_inactive_tabs=false
layout_spacing=4
layout_margin=6
scrollbar_in_view=false
transient_scrollbar=false
transient_groove=false
submenu_overlap=2
tooltip_delay=-1
tree_branch_line=true
no_inactiveness=false
respect_DE=true

[GeneralColors]
window.color={c["face"]}
base.color={c["viewBg"]}
alt.base.color={c["viewAlt"]}
button.color={c["face"]}
light.color={c["bevelHighlight"]}
mid.light.color={c["bevelLight"]}
dark.color={c["bevelShadow"]}
mid.color=#A0A0A0
highlight.color={c["selectionBg"]}
inactive.highlight.color={c["selectionInactiveBg"]}
inactive.highlight.text.color={c["selectionTextInactive"]}
tooltip.base.color={c["tooltipBg"]}
text.color={c["text"]}
window.text.color={c["text"]}
button.text.color={c["text"]}
disabled.text.color={c["textDisabled"]}
tooltip.text.color={c["tooltipText"]}
highlight.text.color={c["selectionText"]}
link.color={c["link"]}
link.visited.color={c["visited"]}
progress.indicator.text.color={c["selectionText"]}

[Hacks]
transparent_dolphin_view=false
transparent_pcmanfm_sidepane=false
transparent_pcmanfm_view=false
transparent_ktitle_label=false
transparent_menutitle=false
respect_darkness=false
kcapacitybar_as_progressbar=true
force_size_grip=true
iconless_pushbutton=true
iconless_menu=false
disabled_icon_opacity=65
lxqtmainmenu_iconsize=16
normal_default_pushbutton=true
single_top_toolbar=false
tint_on_mouseover=0
no_selection_tint=true
opaque_colors=false
middle_click_scroll=false

[Window]
interior=true
interior.element=window

[Dialog]
inherits=Window

[PanelButtonCommand]
frame=true
frame.element=button
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
frame.expansion=0
interior=true
interior.element=button
indicator.element=arrow
indicator.size=8
text.normal.color={c["text"]}
text.focus.color={c["text"]}
text.press.color={c["text"]}
text.toggle.color={c["text"]}
text.shadow=0
text.margin=1
text.margin.top=3
text.margin.bottom=3
text.margin.left=8
text.margin.right=8
text.iconspacing=4
min_width=+0.3font
min_height=+0.25font

[PanelButtonTool]
inherits=PanelButtonCommand
frame.element=tbutton
interior.element=tbutton
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=radio
text.normal.color={c["text"]}
text.focus.color={c["text"]}

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=checkbox
text.normal.color={c["text"]}
text.focus.color={c["text"]}

[Focus]
inherits=PanelButtonCommand
frame=true
frame.element=focus
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[GenericFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=common
interior.element=common
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[LineEdit]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=lineedit
interior.element=lineedit
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6
text.normal.color={c["text"]}
text.focus.color={c["text"]}

[ComboBox]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=combo
interior.element=combo
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
indicator.element=carrow
indicator.size=10
text.normal.color={c["text"]}
text.focus.color={c["text"]}
text.press.color={c["text"]}
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=button
interior.element=button
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
indicator.element=spin
indicator.size=8

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow-down
indicator.size=8

[IndicatorArrow]
indicator.element=arrow
indicator.size=8

[TreeExpander]
inherits=PanelButtonCommand
indicator.element=tree
indicator.size=11

[GroupBox]
inherits=GenericFrame
frame=true
interior=false
frame.element=groupbox
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={c["text"]}
text.focus.color={c["text"]}
text.margin=0
text.shadow=0

[ItemView]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=itemview
interior.element=itemview
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.normal.color={c["text"]}
text.normal.inactive.color={c["text"]}
text.focus.color={c["text"]}
text.focus.inactive.color={c["text"]}
text.press.color={c["selectionText"]}
text.press.inactive.color={c["selectionTextInactive"]}
text.toggle.color={c["selectionText"]}
text.toggle.inactive.color={c["selectionTextInactive"]}
text.margin=0
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4

[HeaderSection]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=header
interior.element=header
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
indicator.element=harrow
indicator.size=8
text.normal.color={c["text"]}
text.focus.color={c["text"]}
text.press.color={c["text"]}
text.toggle.color={c["text"]}
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6

[Tab]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=tab
interior.element=tab
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={c["text"]}
text.focus.color={c["text"]}
text.toggle.color={c["text"]}
text.margin.top=3
text.margin.bottom=3
text.margin.left=8
text.margin.right=8

[TabFrame]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=tabframe
interior.element=tabframe
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[TabBarFrame]
inherits=GenericFrame
frame=true
interior=false
frame.element=tabBarFrame
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[Toolbar]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menubar
interior.element=menubar
frame.top=0
frame.bottom=2
frame.left=0
frame.right=0
text.margin=0
text.normal.color={c["text"]}

[ToolbarButton]
inherits=PanelButtonTool

[ToolbarComboBox]
inherits=ComboBox

[ToolbarLineEdit]
inherits=LineEdit

[Menu]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menu
interior.element=menu
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.normal.color={c["text"]}
text.shadow=false
text.margin=0

[MenuItem]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menuitem
interior.element=menuitem
indicator.element=marrow
indicator.size=8
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.normal.color={c["text"]}
text.focus.color={c["selectionText"]}
text.press.color={c["selectionText"]}
text.toggle.color={c["selectionText"]}
text.margin.top=2
text.margin.bottom=2
text.margin.left=8
text.margin.right=8
text.iconspacing=6

[MenuBar]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menubar
interior.element=menubar
frame.top=0
frame.bottom=2
frame.left=0
frame.right=0
text.normal.color={c["text"]}

[MenuBarItem]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=menubaritem
interior.element=menubaritem
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.normal.color={c["text"]}
text.focus.color={c["text"]}
text.press.color={c["selectionText"]}
text.margin.top=2
text.margin.bottom=2
text.margin.left=6
text.margin.right=6

[Scrollbar]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=sbarrow
indicator.size=16

[ScrollbarSlider]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=scrollbarslider
interior.element=scrollbarslider
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
indicator.size=0

[ScrollbarGroove]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=groove
interior.x.patternsize=16
interior.y.patternsize=16

[Slider]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=slider
interior.element=slider
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=progress
interior.element=progress
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.margin=0
text.normal.color={c["text"]}

[ProgressbarContents]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=progress-pattern
interior.x.patternsize=10
interior.y.patternsize=16

[ToolTip]
inherits=GenericFrame
frame=true
interior=true
frame.element=tooltip
interior.element=tooltip
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.shadow=0
text.margin=0
text.normal.color={c["tooltipText"]}

[Dock]
inherits=PanelButtonCommand
frame=true
interior=true
frame.element=dock
interior.element=dock
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.normal.color={c["text"]}

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.normal.color={c["text"]}
text.bold=true

[StatusBar]
inherits=GenericFrame
frame=true
interior=true
frame.element=statusbar
interior.element=statusbar
frame.top=2
frame.bottom=0
frame.left=0
frame.right=0

[SizeGrip]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=resize-grip
indicator.size=13

[Splitter]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=splitter
indicator.element=splitter-grip
indicator.size=4
"""


def _build_dolphin_qss(c: dict[str, str]) -> str:
    """Surgical Win2000 QSS for Dolphin: 2px sunken inset frames around white file view & Places + etched status bar."""
    return f"""/* Plasma2000 Windows 2000 Explorer inset chrome for KDE Dolphin */
DolphinView {{
    border-top: 1px solid {c["bevelShadow"]};
    border-left: 1px solid {c["bevelShadow"]};
    border-right: 1px solid {c["bevelHighlight"]};
    border-bottom: 1px solid {c["bevelHighlight"]};
    background-color: {c["viewBg"]};
}}
DolphinView > KItemListContainer {{
    border-top: 1px solid {c["bevelDark"]};
    border-left: 1px solid {c["bevelDark"]};
    border-right: 1px solid {c["bevelLight"]};
    border-bottom: 1px solid {c["bevelLight"]};
}}
PlacesPanel {{
    border-top: 1px solid {c["bevelShadow"]};
    border-left: 1px solid {c["bevelShadow"]};
    border-right: 1px solid {c["bevelHighlight"]};
    border-bottom: 1px solid {c["bevelHighlight"]};
    background-color: {c["viewBg"]};
}}
PlacesPanel > KItemListContainer {{
    border-top: 1px solid {c["bevelDark"]};
    border-left: 1px solid {c["bevelDark"]};
    border-right: 1px solid {c["bevelLight"]};
    border-bottom: 1px solid {c["bevelLight"]};
}}
DolphinStatusBar {{
    background-color: {c["face"]};
    border-top: 1px solid {c["bevelShadow"]};
    padding: 1px 3px;
}}
"""


def _build_konsole_qss(c: dict[str, str]) -> str:
    """Surgical Win2000 QSS for Konsole: authentic 2px sunken 3D inset bezel around the terminal viewport."""
    return f"""/* Plasma2000 Windows 2000 sunken terminal viewport chrome for KDE Konsole */
Konsole--ViewSplitter {{
    border-top: 1px solid {c["bevelShadow"]};
    border-left: 1px solid {c["bevelShadow"]};
    border-right: 1px solid {c["bevelHighlight"]};
    border-bottom: 1px solid {c["bevelHighlight"]};
}}
Konsole--TabbedViewContainer {{
    border-top: 1px solid {c["bevelDark"]};
    border-left: 1px solid {c["bevelDark"]};
    border-right: 1px solid {c["bevelLight"]};
    border-bottom: 1px solid {c["bevelLight"]};
}}
"""


def generate_kvantum(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    theme_id = tokens["meta"]["id"]
    c = tokens["colors"]
    kv_dir = ensure_dir(out_root / "Kvantum" / theme_id)
    write_text(kv_dir / f"{theme_id}.svg", _build_kvantum_svg(c))
    write_text(kv_dir / f"{theme_id}.kvconfig", _build_kvconfig(tokens))
    write_text(kv_dir / "dolphin.qss", _build_dolphin_qss(c))
    write_text(kv_dir / "konsole.qss", _build_konsole_qss(c))

    # Per-app Dolphin Kvantum variant: keeps Win2000 cobalt-sky (#548CD0) for itemview-toggled
    # so BOTH unfocused Places black text AND focused file-view white text remain crisp when
    # Dolphin runs with dolphin.qss (while System Settings & all other apps stay pure #0A246A!).
    dolphin_kv_id = f"{theme_id}-Dolphin"
    dolphin_kv_dir = ensure_dir(out_root / "Kvantum" / dolphin_kv_id)
    write_text(dolphin_kv_dir / f"{dolphin_kv_id}.svg", _build_kvantum_svg(c, itemview_toggled_bg="#548CD0"))
    write_text(dolphin_kv_dir / f"{dolphin_kv_id}.kvconfig", _build_kvconfig(tokens))
    return kv_dir
