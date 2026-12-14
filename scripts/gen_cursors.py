"""Generate the crisp 4K Windows 2000 Xcursor theme for Plasma2000 (pure Python, zero external deps)."""

from __future__ import annotations

import struct
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_text

# Palette for pixel-art cursor grids: (R, G, B, A)
PALETTE: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),          # transparent
    "K": (0, 0, 0, 255),        # crisp black outline
    "W": (255, 255, 255, 255),  # pure Win2000 white
    "G": (212, 208, 200, 255),  # Win2000 warm stone face (#D4D0C8)
    "D": (128, 128, 128, 255),  # shadow gray
    "B": (10, 36, 106, 255),    # classic Win2000 navy (#0A246A)
    "C": (58, 110, 165, 255),   # classic Win2000 slate blue (#3A6EA5)
    "Y": (216, 184, 88, 255),   # hourglass sand
}


def _parse_grid(rows: list[str]) -> tuple[int, int, list[tuple[int, int, int, int]]]:
    h = len(rows)
    w = max(len(r) for r in rows)
    pixels: list[tuple[int, int, int, int]] = []
    for r in rows:
        padded = r.ljust(w, ".")
        for ch in padded:
            pixels.append(PALETTE[ch])
    return w, h, pixels


def _scale_nn(
    w: int,
    h: int,
    pixels: list[tuple[int, int, int, int]],
    scale: int,
    canvas: int,
    xhot: int,
    yhot: int,
) -> tuple[int, int, int, int, bytes]:
    """Nearest-neighbor integer scale onto a square canvas, returning premultiplied BGRA bytes."""
    sw, sh = w * scale, h * scale
    cw = max(canvas, sw)
    ch = max(canvas, sh)
    # Center if the sprite is smaller than canvas and hotspot is interior; keep top-left anchored if hotspot is near 0
    ox = 0 if xhot <= 2 else (cw - sw) // 2
    oy = 0 if yhot <= 2 else (ch - sh) // 2

    buf = bytearray(cw * ch * 4)
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[y * w + x]
            if a == 0:
                continue
            # Xcursor expects premultiplied ARGB stored as little-endian uint32 -> bytes B, G, R, A
            pr = (r * a) // 255
            pg = (g * a) // 255
            pb = (b * a) // 255
            px_bytes = bytes((pb, pg, pr, a))
            for dy in range(scale):
                ny = oy + y * scale + dy
                if ny < 0 or ny >= ch:
                    continue
                row_off = ny * cw * 4
                for dx in range(scale):
                    nx = ox + x * scale + dx
                    if 0 <= nx < cw:
                        idx = row_off + nx * 4
                        buf[idx : idx + 4] = px_bytes

    new_xhot = min(cw - 1, max(0, ox + xhot * scale))
    new_yhot = min(ch - 1, max(0, oy + yhot * scale))
    return cw, ch, new_xhot, new_yhot, bytes(buf)


def _write_xcursor(path: Path, grid: list[str], xhot: int, yhot: int) -> None:
    """Write a multi-size (24, 32, 48) binary Xcursor file."""
    w, h, pixels = _parse_grid(grid)
    # (nominal_size, integer_scale, canvas_px)
    variants = [
        (24, 1, 24),
        (32, 2, 32),
        (48, 2, 48),
    ]
    # If sprite is <= 16px, scale 3x for 48px so 4K large cursors stay crisp & proportionate
    if max(w, h) <= 16:
        variants = [(24, 1, 24), (32, 2, 32), (48, 3, 48)]
    elif max(w, h) <= 22:
        variants = [(24, 1, 24), (32, 1, 32), (48, 2, 48)]

    chunks: list[tuple[int, bytes]] = []
    for nominal, scale, canvas in variants:
        cw, ch, hx, hy, raw = _scale_nn(w, h, pixels, scale, canvas, xhot, yhot)
        chunk_hdr = struct.pack(
            "<IIIIIIIII",
            36,          # header size
            0xFFFD0002,  # XCURSOR_IMAGE_TYPE
            nominal,     # subtype = nominal size
            1,           # version
            cw,
            ch,
            hx,
            hy,
            50,          # delay (ms)
        )
        chunks.append((nominal, chunk_hdr + raw))

    ntoc = len(chunks)
    file_hdr = struct.pack("<4sIII", b"Xcur", 16, 0x00010000, ntoc)
    toc_size = ntoc * 12
    offset = 16 + toc_size
    toc = bytearray()
    body = bytearray()
    for nominal, chunk in chunks:
        toc += struct.pack("<III", 0xFFFD0002, nominal, offset)
        body += chunk
        offset += len(chunk)

    ensure_dir(path.parent)
    path.write_bytes(file_hdr + bytes(toc) + bytes(body))


# ============================================================================
# Authentic Classic Windows 2000 Pixel-Art Cursor Masters
# ============================================================================

CURSOR_ARROW = [
    "K...............",
    "KK..............",
    "KWK.............",
    "KWWK............",
    "KWWWK...........",
    "KWWWWK..........",
    "KWWWWWK.........",
    "KWWWWWWK........",
    "KWWWWWWWK.......",
    "KWWWWWWWWK......",
    "KWWWWWWWWWKK....",
    "KWWWWWKKKKKK....",
    "KWWKWWK.........",
    "KWK.KWWK........",
    "KK..KWWK........",
    ".....KWWK.......",
    ".....KWWK.......",
    "......KK........",
]

CURSOR_HAND = [
    ".....KK.........",
    "....KWWK........",
    "....KWWK........",
    "....KWWK........",
    "....KWWK........",
    "....KWWKKK......",
    "....KWWKWWKKK...",
    "....KWWKWWKWWKK.",
    "..KKKWWKWWKWWKWK",
    ".KWWKWWWWWWWWWWK",
    ".KWWKWWWWWWWWWWK",
    "..KWWWWWWWWWWWWK",
    "..KWWWWWWWWWWWWK",
    "...KWWWWWWWWWWWK",
    "...KWWWWWWWWWWK.",
    "....KWWWWWWWWWK.",
    "....KWWWWWWWWK..",
    ".....KKKKKKKK...",
]

CURSOR_GRAB = [
    "....KK.KK.......",
    "...KWWKWWKK.....",
    "...KWWKWWKWWK...",
    ".KKKWWKWWKWWK...",
    "KWWKWWKWWKWWK...",
    "KWWKWWKWWKWWKK..",
    "KWWWWWWWWWWKWWK.",
    ".KWWWWWWWWWWWWK.",
    ".KWWWWWWWWWWWWK.",
    "..KWWWWWWWWWWWK.",
    "..KWWWWWWWWWWK..",
    "...KWWWWWWWWWK..",
    "...KWWWWWWWWK...",
    "....KKKKKKKK....",
]

CURSOR_IBEAM = [
    "WWWWWWWWW",
    "WKKKWKKKW",
    "WWWKWWKWW",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "...WKW...",
    "WWWKWWKWW",
    "WKKKWKKKW",
    "WWWWWWWWW",
]

CURSOR_VTEXT = [
    "WWW............WWW",
    "WKW............WKW",
    "WKWWWWWWWWWWWWWWKW",
    "WKKKKKKKKKKKKKKKKW",
    "WKWWWWWWWWWWWWWWKW",
    "WKW............WKW",
    "WWW............WWW",
]

CURSOR_WAIT = [
    "KKKKKKKKKKKKKK",
    "KGGGGGGGGGGGGK",
    "KKKKKKKKKKKKKK",
    ".KWWWWWWWWWWK.",
    ".KWWYYYYYYWWK.",
    "..KWYYYYYYWK..",
    "..KWWYYYYWWK..",
    "...KWWYYWWK...",
    "....KWWWWK....",
    ".....KWWK.....",
    "....KWWYWK....",
    "...KWWYYWWK...",
    "..KWWYYYYWWK..",
    "..KWYYYYYYWK..",
    ".KWYYYYYYYYWK.",
    ".KYYYYYYYYYYK.",
    "KKKKKKKKKKKKKK",
    "KGGGGGGGGGGGGK",
    "KKKKKKKKKKKKKK",
]

CURSOR_PROGRESS = [
    "K.....................",
    "KK....................",
    "KWK...................",
    "KWWK..................",
    "KWWWK.................",
    "KWWWWK................",
    "KWWWWWK...............",
    "KWWWWWWK..............",
    "KWWWWWWWK.............",
    "KWWWWWWWWK..KKKKKKKKK.",
    "KWWWWWKKKK..KGGGGGGGK.",
    "KWWKWWK.....KKKKKKKKK.",
    "KWK.KWWK.....KWWYYWK..",
    "KK..KWWK......KWWYK...",
    ".....KWWK......KWK....",
    "......KK......KWYWK...",
    ".............KWYYYWK..",
    "............KKKKKKKKK.",
    "............KGGGGGGGK.",
    "............KKKKKKKKK.",
]

CURSOR_HELP = [
    "K..................",
    "KK.................",
    "KWK................",
    "KWWK...............",
    "KWWWK..............",
    "KWWWWK.............",
    "KWWWWWK............",
    "KWWWWWWK...........",
    "KWWWWWWWK..........",
    "KWWWWWWWWK..KKKK...",
    "KWWWWWKKKK.KWWWWK..",
    "KWWKWWK....KWKKWWK.",
    "KWK.KWWK...KK.KWWK.",
    "KK..KWWK.....KWWK..",
    ".....KWWK....KWK...",
    "......KK.....KK....",
    ".............KWK...",
    ".............KK....",
]

CURSOR_CROSS = [
    "......WWW......",
    "......WKW......",
    "......WKW......",
    "......WKW......",
    "......WKW......",
    "......WKW......",
    "WWWWWWW.WWWWWWW",
    "WKKKKK...KKKKKW",
    "WWWWWWW.WWWWWWW",
    "......WKW......",
    "......WKW......",
    "......WKW......",
    "......WKW......",
    "......WKW......",
    "......WWW......",
]

CURSOR_NOT_ALLOWED = [
    ".....KKKKKK.....",
    "...KKWWWWWWKK...",
    "..KWWKKKKKKWWK..",
    ".KWKK......KKWK.",
    ".KWK.KK.....KWK.",
    "KWK..KKK.....KWK",
    "KWK...KKK....KWK",
    "KWK....KKK...KWK",
    "KWK.....KKK..KWK",
    "KWK......KKK.KWK",
    ".KWK......KKKWK.",
    ".KWKK......KKWK.",
    "..KWWKKKKKKWWK..",
    "...KKWWWWWWKK...",
    ".....KKKKKK.....",
]

CURSOR_NS = [
    "....K....",
    "...KWK...",
    "..KWWWK..",
    ".KWWWWWK.",
    "KWWWWWWWK",
    "KKKWWWK.K",
    "..KWWWK..",
    "..KWWWK..",
    "..KWWWK..",
    "..KWWWK..",
    "..KWWWK..",
    "..KWWWK..",
    "KKKWWWKKK",
    "KWWWWWWWK",
    ".KWWWWWK.",
    "..KWWWK..",
    "...KWK...",
    "....K....",
]
# Fix symmetry on row 5 of CURSOR_NS
CURSOR_NS[5] = "KKKWWWKKK"

CURSOR_EW = [
    "....K........K....",
    "...KK........KK...",
    "..KWK........KWK..",
    ".KWWKKKKKKKKKKWWK.",
    "KWWWWWWWWWWWWWWWWK",
    ".KWWKKKKKKKKKKWWK.",
    "..KWK........KWK..",
    "...KK........KK...",
    "....K........K....",
]

CURSOR_NWSE = [
    "KKKKKKK........",
    "KWWWWWK........",
    "KWWWWK.........",
    "KWWWWWK........",
    "KWWKWWWK.......",
    "KWK.KWWWK......",
    "KK...KWWWK.....",
    "......KWWWK....",
    ".......KWWWK.KK",
    "........KWWWKWW",
    ".........KWWWWK",
    "........KWWWWWK",
    "........KKKKKKK",
]
CURSOR_NWSE[9] = "........KWWKWWK"
CURSOR_NWSE[10] = ".........KWWWWK"

CURSOR_NESW = [row[::-1] for row in CURSOR_NWSE]

CURSOR_MOVE = [
    ".......K.......",
    "......KWK......",
    ".....KWWWK.....",
    "....KWWWWWK....",
    "....KKWWKKK....",
    "..K...KWK...K..",
    ".KK...KWK...KK.",
    "KWWKKKKWKKKKWWK",
    "KWWWWWWWWWWWWWK",
    "KWWKKKKWKKKKWWK",
    ".KK...KWK...KK.",
    "..K...KWK...K..",
    "....KKWWKKK....",
    "....KWWWWWK....",
    ".....KWWWK.....",
    "......KWK......",
    ".......K.......",
]
CURSOR_MOVE[4] = "....KKWWWKK...."
CURSOR_MOVE[12] = "....KKWWWKK...."

CURSOR_COPY = [
    "K..................",
    "KK.................",
    "KWK................",
    "KWWK...............",
    "KWWWK..............",
    "KWWWWK.............",
    "KWWWWWK............",
    "KWWWWWWK...........",
    "KWWWWWWWK..........",
    "KWWWWWWWWK.........",
    "KWWWWWKKKK.KKKKKKKK",
    "KWWKWWK....KWWWWWWK",
    "KWK.KWWK...KWWKKWWK",
    "KK..KWWK...KWKKKKWK",
    ".....KWWK..KWWKKWWK",
    "......KK...KWWWWWWK",
    "...........KKKKKKKK",
]

CURSOR_ALIAS = [
    "K..................",
    "KK.................",
    "KWK................",
    "KWWK...............",
    "KWWWK..............",
    "KWWWWK.............",
    "KWWWWWK............",
    "KWWWWWWK...........",
    "KWWWWWWWK..........",
    "KWWWWWWWWK.........",
    "KWWWWWKKKK.KKKKKKKK",
    "KWWKWWK....KWWWWWWK",
    "KWK.KWWK...KWWKKKKK",
    "KK..KWWK...KWWKKWWK",
    ".....KWWK..KWKWKWWK",
    "......KK...KWWWWWWK",
    "...........KKKKKKKK",
]

CURSOR_MENU = [
    "K..................",
    "KK.................",
    "KWK................",
    "KWWK...............",
    "KWWWK..............",
    "KWWWWK.............",
    "KWWWWWK............",
    "KWWWWWWK...........",
    "KWWWWWWWK..........",
    "KWWWWWWWWK.........",
    "KWWWWWKKKK.KKKKKKKK",
    "KWWKWWK....KBBBBBBK",
    "KWK.KWWK...KWWWWWWK",
    "KK..KWWK...KWKKKKWK",
    ".....KWWK..KWWWWWWK",
    "......KK...KWKKKKWK",
    "...........KKKKKKKK",
]

CURSOR_UP_ARROW = [
    ".....K.....",
    "....KWK....",
    "...KWWWK...",
    "..KWWWWWK..",
    ".KWWWWWWWK.",
    "KWWWWWWWWWK",
    "KKKKWWWKKKK",
    "....KWK....",
    "....KWK....",
    "....KWK....",
    "....KWK....",
    "....KWK....",
    "....KWK....",
    "....KKK....",
]


def generate_cursors(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    theme_id = f"{meta['id']}-Cursors"
    theme_dir = ensure_dir(out_root / "icons" / theme_id)
    cur_dir = ensure_dir(theme_dir / "cursors")

    # (canonical_name, grid, xhot, yhot, symlinks)
    specs: list[tuple[str, list[str], int, int, list[str]]] = [
        (
            "default",
            CURSOR_ARROW,
            0,
            0,
            ["left_ptr", "arrow", "top_left_arrow", "right_ptr", "draft_large", "draft_small", "X_cursor"],
        ),
        (
            "pointer",
            CURSOR_HAND,
            5,
            0,
            ["hand", "hand1", "hand2", "pointing_hand", "link", "e29285e634086352946a0e7090d73106", "9d800788f1b08800ae810202380a0822"],
        ),
        (
            "grab",
            CURSOR_GRAB,
            7,
            7,
            ["openhand", "hand1"],
        ),
        (
            "text",
            CURSOR_IBEAM,
            4,
            9,
            ["xterm", "ibeam"],
        ),
        (
            "vertical-text",
            CURSOR_VTEXT,
            9,
            3,
            [],
        ),
        (
            "wait",
            CURSOR_WAIT,
            7,
            9,
            ["watch"],
        ),
        (
            "progress",
            CURSOR_PROGRESS,
            0,
            0,
            ["left_ptr_watch", "half-busy", "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"],
        ),
        (
            "help",
            CURSOR_HELP,
            0,
            0,
            ["question_arrow", "whats_this", "left_ptr_help", "d9ce0ab605698f320427677b458ad60b"],
        ),
        (
            "crosshair",
            CURSOR_CROSS,
            7,
            7,
            ["cross", "tcross", "plus", "cell"],
        ),
        (
            "not-allowed",
            CURSOR_NOT_ALLOWED,
            7,
            7,
            ["crossed_circle", "no-drop", "forbidden", "dnd-no-drop", "circle", "03b6e0fcb3499374a867c041752298f0"],
        ),
        (
            "ns-resize",
            CURSOR_NS,
            4,
            9,
            ["sb_v_double_arrow", "size_ver", "v_double_arrow", "n-resize", "s-resize", "top_side", "bottom_side", "row-resize", "split_v", "double_arrow", "00008160000006810000408080010102"],
        ),
        (
            "ew-resize",
            CURSOR_EW,
            9,
            4,
            ["sb_h_double_arrow", "size_hor", "h_double_arrow", "e-resize", "w-resize", "left_side", "right_side", "col-resize", "split_h", "028006030e0e7ebffc7f7070c0600140"],
        ),
        (
            "nwse-resize",
            CURSOR_NWSE,
            6,
            6,
            ["size_fdiag", "bd_double_arrow", "top_left_corner", "bottom_right_corner", "nw-resize", "se-resize", "c7088f0f3e6c8088236ef8e1e3e70000"],
        ),
        (
            "nesw-resize",
            CURSOR_NESW,
            6,
            6,
            ["size_bdiag", "fd_double_arrow", "top_right_corner", "bottom_left_corner", "ne-resize", "sw-resize", "fcf1c3c7cd4491d801f1e1c78f100000"],
        ),
        (
            "all-scroll",
            CURSOR_MOVE,
            7,
            8,
            ["fleur", "move", "size_all", "grabbing", "closedhand", "dnd-move", "dnd-none", "4498f0e0c1937ffe01fd06f973665830"],
        ),
        (
            "copy",
            CURSOR_COPY,
            0,
            0,
            ["dnd-copy", "1081e37283d90000800003c07f3ef6bf"],
        ),
        (
            "alias",
            CURSOR_ALIAS,
            0,
            0,
            ["dnd-link", "3085a0e285430894940527032f8b26df"],
        ),
        (
            "context-menu",
            CURSOR_MENU,
            0,
            0,
            [],
        ),
        (
            "up-arrow",
            CURSOR_UP_ARROW,
            5,
            0,
            ["center_ptr", "sb_up_arrow"],
        ),
    ]

    for name, grid, hx, hy, aliases in specs:
        _write_xcursor(cur_dir / name, grid, hx, hy)
        for alias in aliases:
            link_path = cur_dir / alias
            if link_path.exists() or link_path.is_symlink():
                continue
            link_path.symlink_to(name)

    # Write standalone index.theme so KDE plasma-apply-cursortheme, KWin, GTK, and XWayland all discover it
    write_text(
        theme_dir / "index.theme",
        f"[Icon Theme]\nName={meta['displayName']} Cursors\nComment=Crisp classic Windows 2000 4K pixel cursors\nInherits=breeze_cursors\n",
    )
    return theme_dir
