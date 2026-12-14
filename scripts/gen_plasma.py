"""Generate the Plasma2000 KDE Plasma 6 desktoptheme (SVGs, metadata.json, plasmarc, colors)."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, svg_doc, write_json, write_text
from gen_colors import generate_color_scheme


def _r(x: int, y: int, w: int, h: int, fill: str, extra: str = "") -> str:
    attrs = f" {extra}" if extra else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" shape-rendering="crispEdges"{attrs}/>'


def _bevel_9slice(
    prefix: str,
    ox: int,
    oy: int,
    fill: str,
    outer_tl: str,
    outer_br: str,
    inner_tl: str | None,
    inner_br: str | None,
    *,
    cw: int = 24,
    ch: int = 24,
    border: int = 2,
    margins: tuple[int, int, int, int] | None = None,
    include_mask: bool = False,
) -> str:
    """Emit a crisp Plasma 6 KSvg 9-slice group with exact 1px/2px Win2000 mitered bevels."""
    p = f"{prefix}-" if prefix else ""
    b = border
    x0, x1, x2 = ox, ox + b, ox + b + cw
    y0, y1, y2 = oy, oy + b, oy + b + ch
    out: list[str] = []

    def group(name: str, rects: list[str]) -> None:
        inner = "\n    ".join(rects)
        out.append(f'  <g id="{p}{name}">\n    {inner}\n  </g>')

    # Helper for 2-layer vs 1-layer bevels
    has_inner = inner_tl is not None and inner_br is not None and b >= 2

    # topleft (b x b)
    tl = [_r(x0, y0, b, b, fill), _r(x0, y0, b, 1, outer_tl), _r(x0, y0, 1, b, outer_tl)]
    if has_inner:
        tl += [_r(x0 + 1, y0 + 1, b - 1, 1, inner_tl), _r(x0 + 1, y0 + 1, 1, b - 1, inner_tl)]
    group("topleft", tl)

    # top (cw x b)
    tp = [_r(x1, y0, cw, b, fill), _r(x1, y0, cw, 1, outer_tl)]
    if has_inner:
        tp.append(_r(x1, y0 + 1, cw, 1, inner_tl))
    group("top", tp)

    # topright (b x b)
    tr = [_r(x2, y0, b, b, fill), _r(x2, y0, b - 1, 1, outer_tl), _r(x2 + b - 1, y0, 1, b, outer_br)]
    if has_inner:
        tr += [_r(x2, y0 + 1, b - 2, 1, inner_tl), _r(x2 + b - 2, y0 + 1, 1, b - 1, inner_br)]
    group("topright", tr)

    # left (b x ch)
    lf = [_r(x0, y1, b, ch, fill), _r(x0, y1, 1, ch, outer_tl)]
    if has_inner:
        lf.append(_r(x0 + 1, y1, 1, ch, inner_tl))
    group("left", lf)

    # center (cw x ch)
    group("center", [_r(x1, y1, cw, ch, fill)])

    # right (b x ch)
    rg = [_r(x2, y1, b, ch, fill), _r(x2 + b - 1, y1, 1, ch, outer_br)]
    if has_inner:
        rg.append(_r(x2 + b - 2, y1, 1, ch, inner_br))
    group("right", rg)

    # bottomleft (b x b)
    bl = [_r(x0, y2, b, b, fill), _r(x0, y2, 1, b - 1, outer_tl), _r(x0, y2 + b - 1, b, 1, outer_br)]
    if has_inner:
        bl += [_r(x0 + 1, y2, 1, b - 2, inner_tl), _r(x0 + 1, y2 + b - 2, b - 1, 1, inner_br)]
    group("bottomleft", bl)

    # bottom (cw x b)
    bt = [_r(x1, y2, cw, b, fill), _r(x1, y2 + b - 1, cw, 1, outer_br)]
    if has_inner:
        bt.append(_r(x1, y2 + b - 2, cw, 1, inner_br))
    group("bottom", bt)

    # bottomright (b x b)
    br = [
        _r(x2, y2, b, b, fill),
        _r(x2, y2 + b - 1, b, 1, outer_br),
        _r(x2 + b - 1, y2, 1, b, outer_br),
    ]
    if has_inner:
        br += [_r(x2, y2 + b - 2, b - 1, 1, inner_br), _r(x2 + b - 2, y2, 1, b - 1, inner_br)]
    group("bottomright", br)

    # Content margin hints (top, right, bottom, left)
    if margins is not None:
        mt, mr, mb, ml = margins
        out.append(f'  <rect id="{p}hint-top-margin" x="{x1 + cw // 2 - 1}" y="{y0}" width="2" height="{mt}" fill="#ff00ff" opacity="0"/>')
        out.append(f'  <rect id="{p}hint-bottom-margin" x="{x1 + cw // 2 - 1}" y="{y2 + b - mb}" width="2" height="{mb}" fill="#ff00ff" opacity="0"/>')
        out.append(f'  <rect id="{p}hint-left-margin" x="{x0}" y="{y1 + ch // 2 - 1}" width="{ml}" height="2" fill="#ff00ff" opacity="0"/>')
        out.append(f'  <rect id="{p}hint-right-margin" x="{x2 + b - mr}" y="{y1 + ch // 2 - 1}" width="{mr}" height="2" fill="#ff00ff" opacity="0"/>')

    # Solid opaque mask (zero rounded-corner bleed)
    if include_mask:
        mx = ox + cw + 2 * b + 16
        my = oy
        mp = f"mask-{p}" if prefix else "mask-"
        mx0, mx1, mx2 = mx, mx + b, mx + b + cw
        my0, my1, my2 = my, my + b, my + b + ch
        mask_slices = [
            ("topleft", mx0, my0, b, b),
            ("top", mx1, my0, cw, b),
            ("topright", mx2, my0, b, b),
            ("left", mx0, my1, b, ch),
            ("center", mx1, my1, cw, ch),
            ("right", mx2, my1, b, ch),
            ("bottomleft", mx0, my2, b, b),
            ("bottom", mx1, my2, cw, b),
            ("bottomright", mx2, my2, b, b),
        ]
        for sname, sx, sy, sw, sh in mask_slices:
            out.append(f'  <rect id="{mp}{sname}" x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="#000000"/>')

    return "\n".join(out)


def _dither_pattern_defs(c: dict[str, str]) -> str:
    return f"""    <pattern id="win2000Dither" width="2" height="2" patternUnits="userSpaceOnUse">
      <rect x="0" y="0" width="2" height="2" fill="{c["ditherDark"]}"/>
      <rect x="0" y="0" width="1" height="1" fill="{c["ditherLight"]}"/>
      <rect x="1" y="1" width="1" height="1" fill="{c["ditherLight"]}"/>
    </pattern>
    <pattern id="win2000ActiveTaskDither" width="2" height="2" patternUnits="userSpaceOnUse">
      <rect x="0" y="0" width="2" height="2" fill="{c["face"]}"/>
      <rect x="0" y="0" width="1" height="1" fill="#FFFFFF"/>
      <rect x="1" y="1" width="1" height="1" fill="#FFFFFF"/>
    </pattern>"""


def _bevel_9slice_inset(
    prefix: str,
    ox: int,
    oy: int,
    fill: str,
    outer_tl: str,
    outer_br: str,
    inner_tl: str,
    inner_br: str,
    *,
    cw: int = 24,
    ch: int = 24,
    gap: int = 2,
    margins: tuple[int, int, int, int] = (4, 4, 4, 4),
) -> str:
    """9-slice Win2000 button with a clean transparent outer gap so adjacent taskbar items stay separated."""
    p = f"{prefix}-" if prefix else ""
    b = 2 + gap  # outer transparent gap + 2px crisp bevel
    x0, x1, x2 = ox, ox + b, ox + b + cw
    y0, y1, y2 = oy, oy + b, oy + b + ch
    out: list[str] = []

    def g(name: str, rects: list[str]) -> None:
        inner = "\n    ".join(rects)
        out.append(f'  <g id="{p}{name}">\n    {inner}\n  </g>')

    # Transparent bounding box helper keeps exact slice extents for KSvg
    def bg(rx: int, ry: int, rw: int, rh: int) -> str:
        return f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="none"/>'

    # topleft (b x b): gap on top/left, bevel starts at (x0+gap, y0+gap)
    g("topleft", [
        bg(x0, y0, b, b),
        _r(x0 + gap, y0 + gap, 2, 2, fill),
        _r(x0 + gap, y0 + gap, 2, 1, outer_tl),
        _r(x0 + gap, y0 + gap, 1, 2, outer_tl),
        _r(x0 + gap + 1, y0 + gap + 1, 1, 1, inner_tl),
    ])
    # top (cw x b)
    g("top", [
        bg(x1, y0, cw, b),
        _r(x1, y0 + gap, cw, 1, outer_tl),
        _r(x1, y0 + gap + 1, cw, 1, inner_tl),
    ])
    # topright (b x b)
    g("topright", [
        bg(x2, y0, b, b),
        _r(x2, y0 + gap, 2, 2, fill),
        _r(x2, y0 + gap, 1, 1, outer_tl),
        _r(x2 + 1, y0 + gap, 1, 2, outer_br),
        _r(x2, y0 + gap + 1, 1, 1, inner_br),
    ])
    # left (b x ch)
    g("left", [
        bg(x0, y1, b, ch),
        _r(x0 + gap, y1, 1, ch, outer_tl),
        _r(x0 + gap + 1, y1, 1, ch, inner_tl),
    ])
    # center (cw x ch)
    g("center", [_r(x1, y1, cw, ch, fill)])
    # right (b x ch)
    g("right", [
        bg(x2, y1, b, ch),
        _r(x2, y1, 1, ch, inner_br),
        _r(x2 + 1, y1, 1, ch, outer_br),
    ])
    # bottomleft (b x b)
    g("bottomleft", [
        bg(x0, y2, b, b),
        _r(x0 + gap, y2, 2, 2, fill),
        _r(x0 + gap, y2, 1, 1, outer_tl),
        _r(x0 + gap, y2 + 1, 2, 1, outer_br),
        _r(x0 + gap + 1, y2, 1, 1, inner_br),
    ])
    # bottom (cw x b)
    g("bottom", [
        bg(x1, y2, cw, b),
        _r(x1, y2, cw, 1, inner_br),
        _r(x1, y2 + 1, cw, 1, outer_br),
    ])
    # bottomright (b x b)
    g("bottomright", [
        bg(x2, y2, b, b),
        _r(x2, y2, 2, 2, fill),
        _r(x2, y2, 1, 1, inner_br),
        _r(x2, y2 + 1, 2, 1, outer_br),
        _r(x2 + 1, y2, 1, 2, outer_br),
    ])

    mt, mr, mb, ml = margins
    out.append(f'  <rect id="{p}hint-top-margin" x="{x1 + cw // 2 - 1}" y="{y0}" width="2" height="{mt}" fill="#ff00ff" opacity="0"/>')
    out.append(f'  <rect id="{p}hint-bottom-margin" x="{x1 + cw // 2 - 1}" y="{y2 + b - mb}" width="2" height="{mb}" fill="#ff00ff" opacity="0"/>')
    out.append(f'  <rect id="{p}hint-left-margin" x="{x0}" y="{y1 + ch // 2 - 1}" width="{ml}" height="2" fill="#ff00ff" opacity="0"/>')
    out.append(f'  <rect id="{p}hint-right-margin" x="{x2 + b - mr}" y="{y1 + ch // 2 - 1}" width="{mr}" height="2" fill="#ff00ff" opacity="0"/>')
    return "\n".join(out)


def _svg_panel_background(c: dict[str, str]) -> str:
    """Docked Windows 2000 taskbar background: flush at outer screen edges with crisp 2px raised inner edge."""
    # Default (floating/fallback) + edge-specific south/north/east/west panels
    parts = [
        _bevel_9slice(
            "",
            4,
            4,
            c["face"],
            c["bevelLight"],
            c["bevelDark"],
            c["bevelHighlight"],
            c["bevelShadow"],
            cw=32,
            ch=32,
            border=2,
            margins=(3, 4, 2, 4),
            include_mask=True,
        ),
        # Bottom-docked taskbar (south-): ONLY top edge gets the crisp 2px raised highlight
        # (#D4D0C8 outer + #FFFFFF inner), left/right/bottom stay flush #D4D0C8 like real Win2000!
        _bevel_9slice(
            "south",
            4,
            52,
            c["face"],
            c["face"],
            c["face"],
            c["bevelHighlight"],
            c["face"],
            cw=32,
            ch=32,
            border=2,
            margins=(3, 2, 2, 2),
            include_mask=True,
        ),
        '  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ]
    return svg_doc(110, 98, "\n".join(parts))


def _svg_tasks(c: dict[str, str]) -> str:
    """Taskbar buttons with crisp 2px separation between adjacent items and refined Win2000 active dither."""
    defs = _dither_pattern_defs(c)
    state_specs = [
        ("normal", c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]),
        ("hover", c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"]),
        # Authentic Win2000 sunken active button: crisp dark-shadow inset + bright putty dither
        ("focus", "url(#win2000ActiveTaskDither)", c["bevelDark"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"]),
        ("minimized", c["face"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"], c["bevelShadow"]),
        ("attention", c["titleActiveStart"], c["bevelHighlight"], c["bevelDark"], c["titleActiveEnd"], c["bevelShadow"]),
    ]

    prefixes = ["", "south-", "north-", "east-", "west-"]
    parts: list[str] = []
    for row_idx, orient in enumerate(prefixes):
        oy = 4 + row_idx * 40
        for col_idx, (sname, fill, otl, obr, itl, ibr) in enumerate(state_specs):
            ox = 4 + col_idx * 40
            full_prefix = f"{orient}{sname}"
            parts.append(
                _bevel_9slice_inset(
                    full_prefix,
                    ox,
                    oy,
                    fill,
                    otl,
                    obr,
                    itl,
                    ibr,
                    cw=24,
                    ch=24,
                    gap=2,
                    margins=(4, 4, 4, 4),
                )
            )

    parts.append('  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>')
    return svg_doc(220, 210, "\n".join(parts), defs=defs)


def _svg_button(c: dict[str, str]) -> str:
    """Plasma QML buttons & toolbar buttons in crisp Win2000 3D bevels."""
    specs = [
        ("normal", c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"], 2),
        ("hover", c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"], 2),
        ("pressed", c["facePressed"], c["bevelDark"], c["bevelHighlight"], c["bevelShadow"], c["bevelLight"], 2),
        ("focus", c["face"], c["bevelDark"], c["bevelDark"], c["bevelHighlight"], c["bevelShadow"], 2),
        # Classic Win2000 flat toolbar buttons that pop into 1px 3D bevel on hover & press!
        ("toolbutton-hover", c["face"], c["bevelHighlight"], c["bevelShadow"], None, None, 1),
        ("toolbutton-pressed", c["facePressed"], c["bevelShadow"], c["bevelHighlight"], None, None, 1),
    ]
    parts: list[str] = []
    for idx, (name, fill, otl, obr, itl, ibr, b) in enumerate(specs):
        ox = 4 + idx * 40
        parts.append(
            _bevel_9slice(
                name,
                ox,
                4,
                fill,
                otl,
                obr,
                itl,
                ibr,
                cw=24,
                ch=24,
                border=b,
                margins=(4, 8, 4, 8),
            )
        )
    parts.append('  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>')
    return svg_doc(260, 44, "\n".join(parts))


def _svg_frame(c: dict[str, str]) -> str:
    """Plain, raised, and sunken frames (sunken = iconic Win2000 tray/status well!)."""
    parts = [
        _bevel_9slice("plain", 4, 4, c["face"], c["bevelShadow"], c["bevelHighlight"], None, None, border=1, margins=(4, 4, 4, 4)),
        _bevel_9slice("raised", 44, 4, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"], border=2, margins=(4, 4, 4, 4)),
        _bevel_9slice("sunken", 84, 4, c["face"], c["bevelShadow"], c["bevelHighlight"], None, None, border=1, margins=(3, 4, 3, 4)),
        '  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ]
    return svg_doc(130, 44, "\n".join(parts))


def _svg_lineedit(c: dict[str, str]) -> str:
    """Sunken white Win2000 text input box with crisp navy focus accent."""
    parts = [
        _bevel_9slice("base", 4, 4, c["viewBg"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], border=2, margins=(4, 6, 4, 6)),
        _bevel_9slice("hover", 44, 4, c["viewBg"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], border=2, margins=(4, 6, 4, 6)),
        _bevel_9slice("focus", 84, 4, c["viewBg"], c["focus"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], border=2, margins=(4, 6, 4, 6)),
        '  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ]
    return svg_doc(130, 44, "\n".join(parts))


def _svg_tooltip(c: dict[str, str]) -> str:
    """Iconic Win2000 pale-yellow (#FFFFE1) tooltip with crisp 1px black border."""
    body = _bevel_9slice(
        "",
        4,
        4,
        c["tooltipBg"],
        c["tooltipBorder"],
        c["tooltipBorder"],
        None,
        None,
        cw=28,
        ch=28,
        border=1,
        margins=(5, 7, 5, 7),
        include_mask=True,
    )
    body += '\n  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>'
    return svg_doc(100, 44, body)


def _svg_plasmoidheading(c: dict[str, str]) -> str:
    """Popup header & footer preserving the outer 2px raised Win2000 dialog bevel + etched separator."""
    def heading_9slice(prefix: str, ox: int, is_header: bool) -> str:
        cw, ch, b = 24, 24, 2
        x0, x1, x2 = ox, ox + b, ox + b + cw
        y0, y1, y2 = 4, 4 + b, 4 + b + ch
        out: list[str] = []

        def g(name: str, rects: list[str]) -> None:
            out.append(f'  <g id="{prefix}-{name}">\n    ' + "\n    ".join(rects) + "\n  </g>")

        if is_header:
            # Preserve outer 2px raised dialog bevel on top/left/right; etched divider on bottom
            top_l = [
                _r(x0, y0, b, b, c["face"]),
                _r(x0, y0, b, 1, c["bevelLight"]),
                _r(x0, y0, 1, b, c["bevelLight"]),
                _r(x0 + 1, y0 + 1, 1, 1, c["bevelHighlight"]),
            ]
            top_c = [
                _r(x1, y0, cw, 1, c["bevelLight"]),
                _r(x1, y0 + 1, cw, 1, c["bevelHighlight"]),
            ]
            top_r = [
                _r(x2, y0, b, b, c["face"]),
                _r(x2, y0, 1, 1, c["bevelLight"]),
                _r(x2 + 1, y0, 1, b, c["bevelDark"]),
                _r(x2, y0 + 1, 1, 1, c["bevelShadow"]),
            ]
            left_r = [
                _r(x0, y1, 1, ch, c["bevelLight"]),
                _r(x0 + 1, y1, 1, ch, c["bevelHighlight"]),
            ]
            right_r = [
                _r(x2, y1, 1, ch, c["bevelShadow"]),
                _r(x2 + 1, y1, 1, ch, c["bevelDark"]),
            ]
            bot_l = [
                _r(x0, y2, 1, b, c["bevelLight"]),
                _r(x0 + 1, y2, 1, b, c["bevelHighlight"]),
            ]
            bot_c = [
                _r(x1, y2, cw, 1, c["bevelShadow"]),
                _r(x1, y2 + 1, cw, 1, c["bevelHighlight"]),
            ]
            bot_r = [
                _r(x2, y2, 1, b, c["bevelShadow"]),
                _r(x2 + 1, y2, 1, b, c["bevelDark"]),
            ]
        else:
            # Footer: etched divider on top; preserve outer 2px raised dialog bevel on left/right/bottom
            top_l = [
                _r(x0, y0, 1, b, c["bevelLight"]),
                _r(x0 + 1, y0, 1, b, c["bevelHighlight"]),
            ]
            top_c = [
                _r(x1, y0, cw, 1, c["bevelShadow"]),
                _r(x1, y0 + 1, cw, 1, c["bevelHighlight"]),
            ]
            top_r = [
                _r(x2, y0, 1, b, c["bevelShadow"]),
                _r(x2 + 1, y0, 1, b, c["bevelDark"]),
            ]
            left_r = [
                _r(x0, y1, 1, ch, c["bevelLight"]),
                _r(x0 + 1, y1, 1, ch, c["bevelHighlight"]),
            ]
            right_r = [
                _r(x2, y1, 1, ch, c["bevelShadow"]),
                _r(x2 + 1, y1, 1, ch, c["bevelDark"]),
            ]
            bot_l = [
                _r(x0, y2, b, b, c["face"]),
                _r(x0, y2, 1, 1, c["bevelLight"]),
                _r(x0, y2 + 1, b, 1, c["bevelDark"]),
                _r(x0 + 1, y2, 1, 1, c["bevelShadow"]),
            ]
            bot_c = [
                _r(x1, y2, cw, 1, c["bevelShadow"]),
                _r(x1, y2 + 1, cw, 1, c["bevelDark"]),
            ]
            bot_r = [
                _r(x2, y2, b, b, c["face"]),
                _r(x2, y2, 1, 1, c["bevelShadow"]),
                _r(x2, y2 + 1, b, 1, c["bevelDark"]),
                _r(x2 + 1, y2, 1, b, c["bevelDark"]),
            ]

        g("topleft", top_l)
        g("top", top_c)
        g("topright", top_r)
        g("left", left_r)
        g("center", [_r(x1, y1, cw, ch, c["face"])])
        g("right", right_r)
        g("bottomleft", bot_l)
        g("bottom", bot_c)
        g("bottomright", bot_r)
        return "\n".join(out)

    body = "\n".join([
        heading_9slice("header", 4, True),
        heading_9slice("footer", 44, False),
        '  <rect id="hint-top-margin" x="16" y="4" width="2" height="6" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-bottom-margin" x="16" y="26" width="2" height="6" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-left-margin" x="4" y="16" width="8" height="2" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-right-margin" x="24" y="16" width="8" height="2" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-stretch-borders" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ])
    return svg_doc(90, 44, body)


def _svg_radiobutton(c: dict[str, str]) -> str:
    """Authentic Windows 2000 sunken 14x14 circular white-well radio button for Plasma QML."""
    def radio_well(gid: str, ox: int, oy: int, fill: str, outer_tl: str, inner_tl: str, outer_br: str, inner_br: str) -> str:
        # Crisp pixel-art Win2000 circular bevel (14x14)
        rects = [
            f'<rect x="{ox}" y="{oy}" width="14" height="14" fill="none"/>',
            # White interior well
            _r(ox + 3, oy + 2, 8, 10, fill),
            _r(ox + 2, oy + 3, 10, 8, fill),
            # Outer top-left shadow arc (#808080)
            _r(ox + 4, oy + 1, 6, 1, outer_tl),
            _r(ox + 2, oy + 2, 2, 1, outer_tl),
            _r(ox + 1, oy + 3, 1, 1, outer_tl),
            _r(ox + 1, oy + 4, 1, 6, outer_tl),
            _r(ox + 2, oy + 10, 1, 1, outer_tl),
            # Inner top-left dark arc (#404040)
            _r(ox + 4, oy + 2, 6, 1, inner_tl),
            _r(ox + 3, oy + 3, 1, 1, inner_tl),
            _r(ox + 2, oy + 4, 1, 6, inner_tl),
            # Inner bottom-right putty arc (#D4D0C8)
            _r(ox + 10, oy + 3, 1, 1, inner_br),
            _r(ox + 11, oy + 4, 1, 6, inner_br),
            _r(ox + 10, oy + 10, 1, 1, inner_br),
            _r(ox + 4, oy + 11, 6, 1, inner_br),
            # Outer bottom-right highlight arc (#FFFFFF)
            _r(ox + 10, oy + 2, 2, 1, outer_br),
            _r(ox + 12, oy + 3, 1, 7, outer_br),
            _r(ox + 11, oy + 10, 1, 2, outer_br),
            _r(ox + 4, oy + 12, 7, 1, outer_br),
        ]
        return f'  <g id="{gid}">\n    ' + "\n    ".join(rects) + "\n  </g>"

    parts = [
        '  <rect id="hint-size" x="0" y="0" width="14" height="14" fill="#ff00ff" opacity="0"/>',
        radio_well("normal", 2, 2, c["viewBg"], c["bevelShadow"], c["bevelDark"], c["bevelHighlight"], c["face"]),
        radio_well("checked", 20, 2, c["viewBg"], c["bevelShadow"], c["bevelDark"], c["bevelHighlight"], c["face"]),
        radio_well("hover", 38, 2, c["viewBg"], c["focus"], c["bevelDark"], c["bevelHighlight"], c["face"]),
        radio_well("focus", 56, 2, c["viewBg"], c["focus"], c["focus"], c["bevelHighlight"], c["face"]),
        # Transparent shadow so Plasma draws zero soft glow
        '  <g id="shadow"><rect x="74" y="2" width="14" height="14" fill="none"/></g>',
        # Crisp 4x4 pixel black dot for checked symbol
        '  <g id="symbol">\n'
        '    <rect x="92" y="2" width="14" height="14" fill="none"/>\n'
        f'    {_r(98, 7, 2, 4, c["text"])}\n'
        f'    {_r(97, 8, 4, 2, c["text"])}\n'
        '  </g>',
    ]
    return svg_doc(110, 18, "\n".join(parts))


def _svg_switch(c: dict[str, str]) -> str:
    """Squared Windows 2000 mechanical rocker switch (sunken trough + 3D raised square thumb)."""
    def thumb(gid: str, ox: int, oy: int, face: str, pressed: bool = False) -> str:
        tl1, tl2 = (c["bevelDark"], c["bevelShadow"]) if pressed else (c["bevelHighlight"], c["bevelLight"])
        br1, br2 = (c["bevelHighlight"], c["bevelLight"]) if pressed else (c["bevelDark"], c["bevelShadow"])
        rects = [
            _r(ox, oy, 14, 16, face),
            _r(ox, oy, 14, 1, tl1),
            _r(ox, oy, 1, 16, tl1),
            _r(ox + 1, oy + 1, 12, 1, tl2),
            _r(ox + 1, oy + 1, 1, 14, tl2),
            _r(ox, oy + 15, 14, 1, br1),
            _r(ox + 13, oy, 1, 16, br1),
            _r(ox + 1, oy + 14, 12, 1, br2),
            _r(ox + 12, oy + 1, 1, 14, br2),
            # Tiny 2-line tactile grip marks on thumb
            _r(ox + 5, oy + 5, 1, 6, c["bevelShadow"]),
            _r(ox + 6, oy + 5, 1, 6, c["bevelHighlight"]),
            _r(ox + 8, oy + 5, 1, 6, c["bevelShadow"]),
            _r(ox + 9, oy + 5, 1, 6, c["bevelHighlight"]),
        ]
        return f'  <g id="{gid}">\n    ' + "\n    ".join(rects) + "\n  </g>"

    parts = [
        '  <rect id="hint-bar-size" x="0" y="0" width="32" height="16" fill="#ff00ff" opacity="0"/>',
        # Sunken inactive trough (#ECE9E2 inside dark/highlight bevel)
        _bevel_9slice("inactive", 2, 2, c["bevelLight"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["face"], cw=20, ch=12, border=2, margins=(2, 2, 2, 2)),
        # Sunken active trough (#0A246A navy!)
        _bevel_9slice("active", 32, 2, c["selectionBg"], c["bevelDark"], c["bevelHighlight"], c["bevelDark"], c["face"], cw=20, ch=12, border=2, margins=(2, 2, 2, 2)),
        thumb("handle", 64, 2, c["face"], False),
        thumb("handle-active", 82, 2, c["face"], False),
        thumb("handle-hover", 100, 2, c["faceHover"], False),
        thumb("handle-pressed", 118, 2, c["facePressed"], True),
        '  <g id="handle-shadow"><rect x="136" y="2" width="14" height="16" fill="none"/></g>',
    ]
    return svg_doc(156, 24, "\n".join(parts))


def _svg_selection_items(c: dict[str, str], include_selected: bool) -> str:
    """List & view items using high-legibility Win2000 cool slate-blue tint with crisp 1px border.

    Plasma 6 QML sidebars (e.g. ConfigView, System Settings) often paint black Theme.textColor
    over viewitem selection backgrounds; using a cool Win2000 ice-blue tint ensures 100% readability.
    """
    hover_bg = c["hoverBg"]
    sel_bg = "#C6DAF2"
    sel_hover_bg = "#B4CEEE"
    parts = [
        _bevel_9slice("normal", 4, 4, "none", "none", "none", None, None, border=1, margins=(4, 6, 4, 6)),
        _bevel_9slice("hover", 40, 4, hover_bg, c["hoverBorder"], c["hoverBorder"], None, None, border=1, margins=(4, 6, 4, 6)),
        _bevel_9slice("pressed", 76, 4, sel_bg, c["focus"], c["focus"], None, None, border=1, margins=(4, 6, 4, 6)),
    ]
    if include_selected:
        parts.append(_bevel_9slice("selected", 112, 4, sel_bg, c["focus"], c["focus"], None, None, border=1, margins=(4, 6, 4, 6)))
        parts.append(_bevel_9slice("selected+hover", 148, 4, sel_hover_bg, c["focus"], c["focus"], None, None, border=1, margins=(4, 6, 4, 6)))
    parts.append('  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>')
    return svg_doc(190, 40, "\n".join(parts))


def _svg_tabbar(c: dict[str, str]) -> str:
    """Classic Win2000 raised 3D active tabs; south-active-tab stays transparent so bottom taskbar applets (Start button) never get a double bevel."""
    parts: list[str] = []
    for idx, side in enumerate(["north", "east", "west"]):
        ox = 4 + idx * 38
        parts.append(
            _bevel_9slice(
                f"{side}-active-tab",
                ox,
                4,
                c["face"],
                c["bevelHighlight"],
                c["bevelDark"],
                c["bevelLight"],
                c["bevelShadow"],
                border=2,
                margins=(4, 8, 4, 8),
            )
        )
    # Transparent south-active-tab (0-opacity) prevents Plasma's bottom panel from drawing
    # an extra raised border around our sunken Win2000 Start button when open.
    sx = 4 + 3 * 38
    for part_name, rx, ry, rw, rh in [
        ("topleft", sx, 4, 2, 2),
        ("top", sx + 2, 4, 24, 2),
        ("topright", sx + 26, 4, 2, 2),
        ("left", sx, 6, 2, 24),
        ("center", sx + 2, 6, 24, 24),
        ("right", sx + 26, 6, 2, 24),
        ("bottomleft", sx, 30, 2, 2),
        ("bottom", sx + 2, 30, 24, 2),
        ("bottomright", sx + 26, 30, 2, 2),
    ]:
        parts.append(f'  <rect id="south-active-tab-{part_name}" x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="#000000" opacity="0"/>')
    parts.append(f'  <rect id="south-active-tab-hint-top-margin" x="{sx + 13}" y="4" width="2" height="1" fill="#ff00ff" opacity="0"/>')
    parts.append(f'  <rect id="south-active-tab-hint-bottom-margin" x="{sx + 13}" y="31" width="2" height="1" fill="#ff00ff" opacity="0"/>')
    parts.append(f'  <rect id="south-active-tab-hint-left-margin" x="{sx}" y="17" width="1" height="2" fill="#ff00ff" opacity="0"/>')
    parts.append(f'  <rect id="south-active-tab-hint-right-margin" x="{sx + 27}" y="17" width="1" height="2" fill="#ff00ff" opacity="0"/>')
    parts.append('  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>')
    return svg_doc(170, 44, "\n".join(parts))


def _svg_bar_meter(c: dict[str, str]) -> str:
    """Classic Win2000 sunken progress trough + tiled 8px #0A246A cobalt segmented blocks."""
    # Active center tile: 10px wide (8px navy block + 2px putty gap), 10px tall (1px putty top/bottom margin)
    ox, oy, cw, ch, b = 44, 4, 10, 10, 1
    x0, x1, x2 = ox, ox + b, ox + b + cw
    y0, y1, y2 = oy, oy + b, oy + b + ch

    def _g(gid: str, rects: list[str]) -> str:
        return f'  <g id="{gid}">\n    ' + "\n    ".join(rects) + "\n  </g>"

    active_parts = [
        _g("bar-active-center", [
            _r(x1, y1, cw, ch, c["face"]),
            _r(x1, y1 + 1, 8, ch - 2, c["selectionBg"]),
        ]),
        _g("bar-active-top", [_r(x1, y0, cw, b, c["face"])]),
        _g("bar-active-bottom", [_r(x1, y2, cw, b, c["face"])]),
        _g("bar-active-left", [_r(x0, y1, b, ch, c["face"])]),
        _g("bar-active-right", [_r(x2, y1, b, ch, c["face"])]),
        _g("bar-active-topleft", [_r(x0, y0, b, b, c["face"])]),
        _g("bar-active-topright", [_r(x2, y0, b, b, c["face"])]),
        _g("bar-active-bottomleft", [_r(x0, y2, b, b, c["face"])]),
        _g("bar-active-bottomright", [_r(x2, y2, b, b, c["face"])]),
    ]

    parts = [
        _bevel_9slice("bar-inactive", 4, 4, c["face"], c["bevelShadow"], c["bevelHighlight"], None, None, cw=24, ch=10, border=1),
        "\n".join(active_parts),
        '  <rect id="hint-bar-size" x="4" y="24" width="14" height="14" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ]
    return svg_doc(84, 44, "\n".join(parts))


def _svg_slider(c: dict[str, str]) -> str:
    """Classic Win2000 sunken slider track and raised 3D thumb handle."""
    def handle(elem_id: str, ox: int, oy: int, w: int, h: int, fill: str) -> str:
        return "\n".join([
            f'  <g id="{elem_id}">',
            "    " + _r(ox, oy, w, h, c["bevelDark"]),
            "    " + _r(ox, oy, w - 1, h - 1, c["bevelHighlight"]),
            "    " + _r(ox + 1, oy + 1, w - 2, h - 2, c["bevelShadow"]),
            "    " + _r(ox + 1, oy + 1, w - 3, h - 3, c["bevelLight"]),
            "    " + _r(ox + 2, oy + 2, w - 4, h - 4, fill),
            "  </g>",
        ])

    parts = [
        _bevel_9slice("groove", 4, 4, c["face"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], cw=24, ch=2, border=2),
        _bevel_9slice("groove-highlight", 40, 4, c["selectionBg"], c["bevelShadow"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], cw=24, ch=2, border=2),
        handle("horizontal-slider-handle", 4, 20, 12, 20, c["face"]),
        handle("horizontal-slider-hover", 20, 20, 12, 20, c["faceHover"]),
        handle("horizontal-slider-focus", 36, 20, 12, 20, c["faceHover"]),
        handle("vertical-slider-handle", 56, 20, 20, 12, c["face"]),
        handle("vertical-slider-hover", 80, 20, 20, 12, c["faceHover"]),
        handle("vertical-slider-focus", 104, 20, 20, 12, c["faceHover"]),
        '  <rect id="hint-handle-size" x="4" y="44" width="12" height="20" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ]
    return svg_doc(130, 70, "\n".join(parts))


def _svg_scrollbar(c: dict[str, str]) -> str:
    """Classic Win2000 dithered scrollbar trough and raised 3D bevel thumb."""
    defs = _dither_pattern_defs(c)
    parts = [
        _bevel_9slice("background-vertical", 4, 4, "url(#win2000Dither)", "url(#win2000Dither)", "url(#win2000Dither)", None, None, cw=12, ch=24, border=1),
        _bevel_9slice("background-horizontal", 26, 4, "url(#win2000Dither)", "url(#win2000Dither)", "url(#win2000Dither)", None, None, cw=24, ch=12, border=1),
        _bevel_9slice("slider", 60, 4, c["face"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"], cw=12, ch=24, border=2),
        _bevel_9slice("mouseover-slider", 84, 4, c["faceHover"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"], cw=12, ch=24, border=2),
        _bevel_9slice("sunken-slider", 108, 4, c["facePressed"], c["bevelHighlight"], c["bevelDark"], c["bevelLight"], c["bevelShadow"], cw=12, ch=24, border=2),
        '  <rect id="hint-scrollbar-size" x="4" y="38" width="16" height="16" fill="#ff00ff" opacity="0"/>',
        '  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    ]
    return svg_doc(136, 60, "\n".join(parts), defs=defs)


def _svg_line(c: dict[str, str]) -> str:
    """Classic Win2000 2px etched horizontal & vertical separator lines."""
    body = "\n".join([
        '  <g id="horizontal-line">',
        "    " + _r(4, 4, 32, 1, c["bevelShadow"]),
        "    " + _r(4, 5, 32, 1, c["bevelHighlight"]),
        "  </g>",
        '  <g id="vertical-line">',
        "    " + _r(4, 12, 1, 32, c["bevelShadow"]),
        "    " + _r(5, 12, 1, 32, c["bevelHighlight"]),
        "  </g>",
    ])
    return svg_doc(44, 50, body)


def generate_plasma_theme(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    theme_id = meta["id"]
    theme_dir = ensure_dir(out_root / "plasma" / "desktoptheme" / theme_id)

    # 1. metadata.json (Plasma 6 format with graceful fallback to default for uncovered third-party widgets)
    metadata = {
        "KPlugin": {
            "Authors": [{"Name": meta["author"]}],
            "Category": "",
            "Description": meta["description"],
            "EnabledByDefault": True,
            "Id": theme_id,
            "License": meta["license"],
            "Name": meta["displayName"],
            "Version": meta["version"],
        },
        "X-Plasma-API": "5.0",
        "X-Plasma-FallbackTheme": "default",
    }
    write_json(theme_dir / "metadata.json", metadata)

    # 2. plasmarc (disable modern transparency/blur so Win2000 3D chrome stays authentic & crisp)
    plasmarc = f"""[Wallpaper]
defaultWallpaperTheme={theme_id}-Blue
defaultFileSuffix=.png
defaultWidth=3840
defaultHeight=2160

[AdaptiveTransparency]
enabled=false

[ContrastEffect]
enabled=false
"""
    write_text(theme_dir / "plasmarc", plasmarc)

    # 3. Embedded colors file so Plasma shell always renders black text on #C0C0C0 silver
    scheme_path = generate_color_scheme(tokens, out_root)
    write_text(theme_dir / "colors", scheme_path.read_text(encoding="utf-8"))

    # 4. Core Panel & Dialog backgrounds (also populate opaque/ & solid/ so Wayland/X11/no-blur stay identical)
    panel_svg = _svg_panel_background(c)
    dialog_svg = svg_doc(
        110,
        50,
        _bevel_9slice(
            "",
            4,
            4,
            c["face"],
            c["bevelLight"],
            c["bevelDark"],
            c["bevelHighlight"],
            c["bevelShadow"],
            cw=32,
            ch=32,
            border=2,
            margins=(4, 4, 4, 4),
            include_mask=True,
        )
        + '\n  <rect id="hint-tile-center" x="0" y="0" width="2" height="2" fill="#00ff00" opacity="0"/>',
    )

    for sub in ["widgets/panel-background.svg", "opaque/widgets/panel-background.svg", "solid/widgets/panel-background.svg"]:
        write_text(theme_dir / sub, panel_svg)

    for sub in ["dialogs/background.svg", "opaque/dialogs/background.svg", "solid/dialogs/background.svg"]:
        write_text(theme_dir / sub, dialog_svg)

    write_text(theme_dir / "widgets/background.svg", dialog_svg)
    write_text(theme_dir / "widgets/translucentbackground.svg", dialog_svg)

    # 5. Interactive Shell Widgets
    write_text(theme_dir / "widgets/tasks.svg", _svg_tasks(c))
    write_text(theme_dir / "widgets/button.svg", _svg_button(c))
    write_text(theme_dir / "widgets/frame.svg", _svg_frame(c))
    write_text(theme_dir / "widgets/lineedit.svg", _svg_lineedit(c))
    write_text(theme_dir / "widgets/tooltip.svg", _svg_tooltip(c))
    write_text(theme_dir / "widgets/plasmoidheading.svg", _svg_plasmoidheading(c))
    write_text(theme_dir / "widgets/listitem.svg", _svg_selection_items(c, include_selected=False))
    write_text(theme_dir / "widgets/viewitem.svg", _svg_selection_items(c, include_selected=True))
    write_text(theme_dir / "widgets/tabbar.svg", _svg_tabbar(c))
    write_text(theme_dir / "widgets/bar_meter_horizontal.svg", _svg_bar_meter(c))
    write_text(theme_dir / "widgets/bar_meter_vertical.svg", _svg_bar_meter(c))
    write_text(theme_dir / "widgets/slider.svg", _svg_slider(c))
    write_text(theme_dir / "widgets/scrollbar.svg", _svg_scrollbar(c))
    write_text(theme_dir / "widgets/line.svg", _svg_line(c))
    write_text(theme_dir / "widgets/radiobutton.svg", _svg_radiobutton(c))
    write_text(theme_dir / "widgets/switch.svg", _svg_switch(c))

    # 6. Authentic Win2000 System Tray Desktoptheme Icon Overrides
    # Plasma checks desktoptheme/<theme>/icons/*.svg BEFORE the system icon theme!
    # Prefer the real SE98/Redmond97 ClipBook PNG embedded in SVG; fall back to vector only if absent.
    real_klipper = None
    for cand in [
        Path.home() / ".local/share/icons/SE98/apps/22/klipper.png",
        Path("/usr/share/icons/SE98/apps/22/klipper.png"),
        Path.home() / ".local/share/icons/SE98/actions/22/edit-paste.png",
        Path.home() / ".local/share/icons/Redmond97/actions/22/edit-paste.png",
    ]:
        if cand.is_file():
            real_klipper = cand
            break

    if real_klipper is not None:
        b64 = base64.b64encode(real_klipper.read_bytes()).decode("ascii")
        img_el = f'<image x="3" y="3" width="16" height="16" image-rendering="pixelated" href="data:image/png;base64,{b64}"/>'
        klipper_svg = svg_doc(
            48,
            24,
            '  <g id="22-22-klipper">\n'
            '    <rect x="0" y="0" width="22" height="22" fill="none"/>\n'
            f'    {img_el}\n'
            '  </g>\n'
            '  <g id="klipper" transform="translate(24,0)">\n'
            '    <rect x="0" y="0" width="22" height="22" fill="none"/>\n'
            f'    {img_el}\n'
            '  </g>',
        )
    else:
        klipper_parts = [
            # 16x16 Win2000 wooden clipboard centered inside 22x22 canvas (x+3, y+3)
            _r(5, 5, 11, 13, "#404040"),
            _r(6, 6, 9, 11, "#B87830"),
            _r(6, 6, 9, 1, "#E0A860"),
            _r(6, 6, 1, 11, "#E0A860"),
            _r(14, 6, 1, 11, "#784810"),
            _r(6, 16, 9, 1, "#784810"),
            _r(7, 8, 8, 9, "#808080"),
            _r(8, 8, 8, 9, "#404040"),
            _r(8, 8, 7, 8, "#FFFFFF"),
            _r(9, 10, 5, 1, "#0A246A"),
            _r(9, 12, 5, 1, "#808080"),
            _r(9, 14, 4, 1, "#808080"),
            _r(8, 4, 5, 3, "#404040"),
            _r(9, 4, 3, 2, "#D4D0C8"),
            _r(9, 4, 3, 1, "#FFFFFF"),
            _r(7, 6, 7, 2, "#404040"),
            _r(8, 6, 5, 1, "#FFFFFF"),
        ]
        klipper_svg = svg_doc(
            48,
            24,
            '  <g id="22-22-klipper">\n'
            '    <rect x="0" y="0" width="22" height="22" fill="none"/>\n    '
            + "\n    ".join(klipper_parts)
            + '\n  </g>\n'
            '  <g id="klipper" transform="translate(24,0)">\n'
            '    <rect x="0" y="0" width="22" height="22" fill="none"/>\n    '
            + "\n    ".join(klipper_parts)
            + "\n  </g>",
        )
    write_text(theme_dir / "icons/klipper.svg", klipper_svg)

    return theme_dir
