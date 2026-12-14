"""Generate the Plasma2000 icon overlay theme (layers cleanly over ClassicOS2000 + Redmond97).

Provides surgical Windows 2000 upgrades:
- Pixel-accurate waving 4-color Windows 2000 Start flag (with flying pixel trail)
- Dedicated Control Panel icon for System Settings (without hijacking sub-category icons)
- Classic golden Win2000 folder for Dolphin + recognizable Firefox globe
- Distinct Win2000 session power icons (Lock, Log Out, Sleep, Restart, Shut Down)
- Full-color Win2000 Dolphin toolbar & View menu action icons (replacing dark monochrome Breeze glyphs)
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, svg_doc, write_text


def _p(x: int, y: int, w: int, h: int, fill: str) -> str:
    return f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" shape-rendering="crispEdges"/>'


def _svg_start_logo() -> str:
    """Pixel-accurate waving Windows 2000 Start button flag (20x16 flag centered in 22x22).

    Proportional 1:1 to the authentic Windows 2000 Professional Start flag (landscape aspect
    ratio, bold black waving silhouette rising up-right, vivid 4-color curved panes, and the
    signature staggered 2-column flying tail on the left). Centered in 22x22 (standard KDE
    SmallMedium icon size) so it renders 1:1 on the taskbar with zero resampling or squishing.
    """
    grid = [
        "......................",
        "......................",
        "......................",
        "...........KKKKKK.....",
        ".........KKKKKKKKKK...",
        "........KKKKRRKKGGKK..",
        ".K..K.KKKKKRRRKKGGGKK.",
        ".K..KKKKKKKRRRKKGGGKK.",
        "........KKKRRRKKGGGKK.",
        ".R..R.RRKKKRRKKKGGKKK.",
        ".R..RRRRKKKKKKKKKKKKK.",
        "........KKKBBKKKYYKKK.",
        ".B..B.BBKKKBBBKKYYYKK.",
        ".B..BBBBKKKBBBKKYYYKK.",
        "........KKKBBKKKYYKKK.",
        ".K..K.KKKKKKKKKKKKKKK.",
        ".K..KKKKKKKKK....KKKK.",
        "....KKKKKKK........KK.",
        "......................",
        "......................",
        "......................",
        "......................",
    ]
    pal = {
        "K": "#000000",
        "R": "#FF0000",
        "G": "#00D800",
        "B": "#0048FF",
        "Y": "#FFE800",
    }
    lines: list[str] = []
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                lines.append(_p(x, y, 1, 1, pal[ch]))
    return svg_doc(22, 22, "\n".join(lines))


def _svg_control_panel() -> str:
    """Authentic Windows 2000 Control Panel icon (beveled Win2000 window + golden gear + sliders)."""
    lines = [
        _p(2, 3, 24, 22, "#404040"),
        _p(2, 3, 23, 21, "#FFFFFF"),
        _p(3, 4, 22, 20, "#808080"),
        _p(3, 4, 21, 19, "#D4D0C8"),
        _p(4, 5, 19, 3, "#0A246A"),
        _p(14, 5, 9, 3, "#3A6EA5"),
        _p(6, 10, 5, 5, "#808080"),
        _p(7, 11, 4, 4, "#FFFFFF"),
        _p(8, 12, 2, 2, "#0A246A"),
        _p(13, 11, 8, 2, "#808080"),
        _p(16, 10, 3, 4, "#404040"),
        _p(16, 10, 2, 3, "#FFFFFF"),
        _p(6, 18, 12, 2, "#808080"),
        _p(9, 17, 3, 4, "#404040"),
        _p(9, 17, 2, 3, "#FFFFFF"),
        _p(19, 15, 4, 14, "#404040"),
        _p(14, 20, 14, 4, "#404040"),
        _p(16, 17, 10, 10, "#404040"),
        _p(20, 16, 2, 12, "#F0C848"),
        _p(15, 21, 12, 2, "#F0C848"),
        _p(17, 18, 8, 8, "#F8DC68"),
        _p(17, 18, 8, 1, "#FFF6B0"),
        _p(17, 18, 1, 8, "#FFF6B0"),
        _p(24, 18, 1, 8, "#B08018"),
        _p(17, 25, 8, 1, "#B08018"),
        _p(19, 20, 4, 4, "#404040"),
        _p(20, 21, 2, 2, "#D4D0C8"),
    ]
    return svg_doc(32, 32, "\n".join(lines))


# =============================================================================
# Distinct Windows 2000 Start Menu Session Power Icons (16x16 crisp pixel art)
# =============================================================================

def _svg_lock() -> str:
    """Classic Windows 2000 golden padlock (Lock Workstation)."""
    lines = [
        # Steel shackle
        _p(5, 2, 6, 1, "#404040"),
        _p(4, 3, 2, 5, "#404040"),
        _p(10, 3, 2, 5, "#404040"),
        _p(5, 3, 1, 4, "#D4D0C8"),
        _p(10, 3, 1, 4, "#808080"),
        _p(6, 2, 4, 1, "#FFFFFF"),
        # Brass lock body
        _p(3, 7, 10, 8, "#404040"),
        _p(4, 8, 8, 6, "#F0C848"),
        _p(4, 8, 8, 1, "#FFF4A8"),
        _p(4, 8, 1, 6, "#FFF4A8"),
        _p(11, 8, 1, 6, "#B08018"),
        _p(4, 13, 8, 1, "#B08018"),
        # Keyhole
        _p(7, 10, 2, 2, "#404040"),
        _p(7, 12, 2, 1, "#000000"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_logout() -> str:
    """Classic Windows 2000 golden key (Log Off)."""
    lines = [
        # Key head
        _p(2, 4, 6, 6, "#404040"),
        _p(3, 5, 4, 4, "#F4CE48"),
        _p(3, 5, 4, 1, "#FFF8B8"),
        _p(4, 6, 2, 2, "#404040"),
        # Key blade + teeth
        _p(8, 6, 7, 3, "#404040"),
        _p(8, 7, 6, 1, "#F4CE48"),
        _p(10, 9, 2, 3, "#404040"),
        _p(10, 9, 1, 2, "#F4CE48"),
        _p(13, 9, 2, 2, "#404040"),
        _p(13, 9, 1, 1, "#F4CE48"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_sleep() -> str:
    """Classic Windows 2000 standby golden crescent moon & stars."""
    lines = [
        # Deep indigo badge backing for crisp visibility on both light & navy
        _p(3, 2, 10, 12, "#0A246A"),
        _p(2, 3, 12, 10, "#0A246A"),
        # Crescent moon (warm yellow)
        _p(6, 4, 4, 1, "#FFE45C"),
        _p(5, 5, 3, 1, "#FFE45C"),
        _p(4, 6, 3, 4, "#FFE45C"),
        _p(5, 10, 3, 1, "#FFE45C"),
        _p(6, 11, 4, 1, "#FFE45C"),
        _p(9, 10, 2, 1, "#F0B828"),
        # Crisp twinkling pixel stars
        _p(11, 4, 1, 1, "#FFFFFF"),
        _p(10, 7, 2, 1, "#A6CAF0"),
        _p(11, 6, 1, 3, "#A6CAF0"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_reboot() -> str:
    """Classic Windows 2000 emerald circular restart arrows."""
    lines = [
        # Top emerald curved arrow (clockwise)
        _p(5, 2, 6, 2, "#006420"),
        _p(4, 3, 8, 2, "#24B048"),
        _p(3, 5, 3, 2, "#24B048"),
        _p(11, 4, 2, 3, "#006420"),
        _p(9, 5, 4, 2, "#24B048"),
        _p(10, 6, 3, 1, "#78E890"),
        # Bottom emerald curved arrow
        _p(5, 12, 6, 2, "#006420"),
        _p(4, 11, 8, 2, "#24B048"),
        _p(10, 9, 3, 2, "#24B048"),
        _p(3, 9, 2, 3, "#006420"),
        _p(3, 9, 4, 2, "#24B048"),
        _p(3, 9, 3, 1, "#78E890"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_shutdown() -> str:
    """Iconic Windows 2000 Shut Down CRT monitor with glowing blue starburst screen (from Win2000 Start menu!)."""
    lines = [
        # Angled beige CRT casing
        _p(2, 2, 11, 10, "#404040"),
        _p(3, 3, 9, 8, "#D4D0C8"),
        _p(3, 3, 9, 1, "#FFFFFF"),
        _p(3, 3, 1, 8, "#FFFFFF"),
        _p(11, 3, 1, 8, "#808080"),
        _p(3, 10, 9, 1, "#808080"),
        # Side CRT depth
        _p(13, 3, 1, 8, "#404040"),
        _p(12, 4, 1, 6, "#A09C94"),
        # Glowing cobalt-blue screen with bright cyan power starburst
        _p(4, 4, 7, 6, "#0A246A"),
        _p(5, 5, 5, 4, "#1C58C8"),
        _p(7, 5, 1, 4, "#A6CAF0"),
        _p(5, 7, 5, 1, "#A6CAF0"),
        _p(7, 6, 1, 2, "#FFFFFF"),
        # Red power indicator + stand
        _p(10, 10, 1, 1, "#E02020"),
        _p(5, 12, 5, 2, "#808080"),
        _p(3, 13, 9, 2, "#404040"),
        _p(4, 13, 7, 1, "#D4D0C8"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


# =============================================================================
# Full-Color Windows 2000 Dolphin Toolbar & View Menu Action Icons (16x16)
# Replaces dark monochrome Breeze glyphs so icons stay vivid on #D4D0C8 & #0A246A!
# =============================================================================

def _svg_split_view() -> str:
    """Classic Win2000 dual-pane split window icon."""
    lines = [
        _p(1, 2, 14, 12, "#404040"),
        _p(2, 3, 12, 2, "#0A246A"),
        _p(8, 3, 6, 2, "#3A6EA5"),
        _p(2, 5, 5, 8, "#FFFFFF"),
        _p(7, 5, 2, 8, "#D4D0C8"),
        _p(7, 5, 1, 8, "#808080"),
        _p(9, 5, 5, 8, "#FFFFFF"),
        # Tiny blue content lines in both panes
        _p(3, 7, 3, 1, "#3A6EA5"),
        _p(3, 9, 3, 1, "#808080"),
        _p(10, 7, 3, 1, "#3A6EA5"),
        _p(10, 9, 3, 1, "#808080"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_view_icons() -> str:
    """Classic Win2000 2x2 golden folder grid (Icon View)."""
    lines = []
    for ox, oy in [(2, 2), (9, 2), (2, 9), (9, 9)]:
        lines += [
            _p(ox, oy, 5, 5, "#404040"),
            _p(ox, oy, 3, 1, "#A67A14"),
            _p(ox + 1, oy + 1, 3, 3, "#F6D45C"),
            _p(ox + 1, oy + 1, 3, 1, "#FFF6B8"),
        ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_view_details() -> str:
    """Classic Win2000 Details list view (mini folder rows + column lines)."""
    lines = [
        _p(1, 2, 14, 12, "#404040"),
        _p(2, 3, 12, 10, "#FFFFFF"),
        _p(2, 3, 12, 2, "#D4D0C8"),
    ]
    for ry in [6, 8, 10]:
        lines += [
            _p(3, ry, 2, 1, "#E2B63C"),
            _p(6, ry, 4, 1, "#0A246A"),
            _p(11, ry, 2, 1, "#808080"),
        ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_view_sort() -> str:
    """Crisp full-color Win2000 Sort By icon (gold/white badge + cobalt arrow — always legible on #0A246A!)."""
    lines = [
        _p(1, 2, 14, 12, "#404040"),
        _p(2, 3, 12, 10, "#FFFFFF"),
        # Blue descending bars on left
        _p(3, 4, 5, 2, "#0A246A"),
        _p(3, 7, 4, 2, "#3A6EA5"),
        _p(3, 10, 3, 2, "#548CD0"),
        # Crisp emerald down-arrow on right
        _p(10, 4, 2, 6, "#189438"),
        _p(9, 9, 4, 1, "#189438"),
        _p(10, 10, 2, 1, "#189438"),
        _p(10, 11, 1, 1, "#189438"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_view_group() -> str:
    """Crisp full-color Win2000 Group By icon (window with blue section headers)."""
    lines = [
        _p(1, 2, 14, 12, "#404040"),
        _p(2, 3, 12, 10, "#FFFFFF"),
        _p(3, 4, 10, 2, "#3A6EA5"),
        _p(4, 7, 4, 1, "#E2B63C"),
        _p(9, 7, 4, 1, "#E2B63C"),
        _p(3, 9, 10, 2, "#3A6EA5"),
        _p(4, 12, 4, 1, "#E2B63C"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_view_preview() -> str:
    """Classic Win2000 thumbnail preview icon (framed sky + sun + green hills)."""
    lines = [
        _p(2, 2, 12, 12, "#404040"),
        _p(3, 3, 10, 10, "#FFFFFF"),
        _p(4, 4, 8, 8, "#88C8F8"),
        _p(5, 5, 2, 2, "#FFE040"),
        _p(4, 9, 4, 3, "#208840"),
        _p(7, 8, 5, 4, "#106830"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_view_hidden() -> str:
    """Classic Win2000 ghosted/hidden folder icon."""
    lines = [
        _p(2, 4, 5, 1, "#808080"),
        _p(1, 5, 14, 8, "#808080"),
        _p(2, 6, 12, 6, "#EAE7E1"),
        _p(2, 6, 12, 1, "#FFFFFF"),
        # Dashed subtle border effect
        _p(4, 8, 2, 1, "#A09C94"),
        _p(8, 8, 2, 1, "#A09C94"),
        _p(6, 10, 4, 1, "#A09C94"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_app_menu() -> str:
    """Classic Win2000 mini menu-window icon (replaces modern hamburger lines)."""
    lines = [
        _p(2, 2, 12, 12, "#404040"),
        _p(3, 3, 10, 10, "#D4D0C8"),
        _p(3, 3, 10, 1, "#FFFFFF"),
        _p(3, 3, 1, 10, "#FFFFFF"),
        _p(4, 5, 8, 2, "#0A246A"),
        _p(4, 8, 8, 1, "#404040"),
        _p(4, 10, 6, 1, "#404040"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_bookmarks() -> str:
    """Classic Windows 2000 golden Favorites star on a crisp white/cream folder."""
    lines = [
        _p(7, 1, 2, 3, "#404040"),
        _p(6, 4, 4, 2, "#404040"),
        _p(1, 5, 14, 3, "#404040"),
        _p(3, 8, 10, 3, "#404040"),
        _p(3, 11, 4, 4, "#404040"),
        _p(9, 11, 4, 4, "#404040"),
        _p(7, 2, 2, 3, "#F8DC50"),
        _p(2, 6, 12, 2, "#F8DC50"),
        _p(4, 8, 8, 2, "#F0C430"),
        _p(4, 10, 3, 4, "#F0C430"),
        _p(9, 10, 3, 4, "#D8A418"),
        _p(6, 5, 2, 2, "#FFF8B8"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


# =============================================================================
# Authentic Windows 2000 System Tray & Toolbar Icons (16x16 pixel art)
# Replaces remaining modern flat/monochrome tray & toolbar glyphs
# =============================================================================

def _svg_clipboard_tray() -> str:
    """Classic Windows 2000 wooden brown clipboard with silver clip and lined white paper."""
    lines = [
        # Wooden clipboard backing
        _p(2, 2, 11, 13, "#404040"),
        _p(3, 3, 9, 11, "#B87830"),
        _p(3, 3, 9, 1, "#E0A860"),
        _p(3, 3, 1, 11, "#E0A860"),
        _p(11, 3, 1, 11, "#784810"),
        _p(3, 13, 9, 1, "#784810"),
        # White paper sheet clipped on top
        _p(4, 5, 8, 9, "#808080"),
        _p(5, 5, 8, 9, "#404040"),
        _p(5, 5, 7, 8, "#FFFFFF"),
        # Crisp text lines on paper
        _p(6, 7, 5, 1, "#0A246A"),
        _p(6, 9, 5, 1, "#808080"),
        _p(6, 11, 4, 1, "#808080"),
        # Silver metal clip at top center
        _p(5, 1, 5, 3, "#404040"),
        _p(6, 1, 3, 2, "#D4D0C8"),
        _p(6, 1, 3, 1, "#FFFFFF"),
        _p(4, 3, 7, 2, "#404040"),
        _p(5, 3, 5, 1, "#FFFFFF"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_brightness_tray() -> str:
    """Classic Windows 2000 bright golden display/sun brightness icon (replaces flat B&W half-sun)."""
    lines = [
        # Crisp golden sun rays (8 directions)
        _p(7, 1, 2, 2, "#C88000"),
        _p(7, 1, 1, 2, "#FFE840"),
        _p(7, 13, 2, 2, "#C88000"),
        _p(7, 13, 1, 2, "#FFE840"),
        _p(1, 7, 2, 2, "#C88000"),
        _p(1, 7, 2, 1, "#FFE840"),
        _p(13, 7, 2, 2, "#C88000"),
        _p(13, 7, 2, 1, "#FFE840"),
        _p(3, 3, 2, 2, "#E0A010"),
        _p(11, 3, 2, 2, "#E0A010"),
        _p(3, 11, 2, 2, "#E0A010"),
        _p(11, 11, 2, 2, "#E0A010"),
        # Sun disc with dark outline + warm golden shading
        _p(5, 4, 6, 8, "#404040"),
        _p(4, 5, 8, 6, "#404040"),
        _p(5, 5, 6, 6, "#F8C820"),
        _p(6, 5, 4, 1, "#FFF690"),
        _p(5, 6, 2, 3, "#FFF690"),
        _p(9, 8, 2, 2, "#D08800"),
        _p(6, 10, 4, 1, "#D08800"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_globe_browser_tray() -> str:
    """Classic Windows 2000 blue/green Internet globe with golden arrow (replaces monochrome globe)."""
    lines = [
        # Globe outline
        _p(5, 2, 6, 12, "#003080"),
        _p(3, 3, 10, 10, "#003080"),
        _p(2, 5, 12, 6, "#003080"),
        # Deep ocean fill + highlight
        _p(5, 3, 6, 10, "#2470D0"),
        _p(3, 5, 10, 6, "#2470D0"),
        _p(4, 4, 8, 8, "#3888E8"),
        _p(5, 4, 3, 2, "#90C8FF"),
        # Classic green pixel continents
        _p(4, 5, 3, 3, "#28A840"),
        _p(5, 8, 2, 3, "#208830"),
        _p(9, 4, 3, 2, "#30B848"),
        _p(8, 6, 4, 3, "#28A840"),
        _p(10, 9, 2, 2, "#208830"),
        # Small golden arrow badge in top-right
        _p(10, 1, 5, 5, "#404040"),
        _p(11, 2, 3, 1, "#FFE448"),
        _p(13, 2, 1, 3, "#FFE448"),
        _p(11, 4, 1, 1, "#F0B418"),
        _p(12, 3, 1, 1, "#F0B418"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_windows_update_tray() -> str:
    """Classic Windows 2000 Windows Update globe + golden download arrow icon."""
    lines = [
        # Globe body (left-top)
        _p(3, 2, 6, 10, "#003080"),
        _p(1, 4, 10, 6, "#003080"),
        _p(2, 3, 8, 8, "#2878D8"),
        _p(3, 3, 3, 2, "#98D0FF"),
        _p(2, 5, 3, 3, "#28A840"),
        _p(6, 4, 3, 3, "#28A840"),
        # Classic raised yellow/gold update arrow shield (bottom-right)
        _p(7, 7, 8, 8, "#404040"),
        _p(8, 8, 6, 6, "#F8D438"),
        _p(8, 8, 6, 1, "#FFF8B0"),
        _p(8, 8, 1, 6, "#FFF8B0"),
        _p(13, 8, 1, 6, "#B88010"),
        _p(8, 13, 6, 1, "#B88010"),
        # Bold cobalt down-arrow inside gold badge
        _p(10, 9, 2, 3, "#0A246A"),
        _p(9, 11, 4, 1, "#0A246A"),
        _p(10, 12, 2, 1, "#0A246A"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_tray_expander(direction: str = "up") -> str:
    """Compact classic Win2000 mini-bevel expander button (replaces giant thin modern ^ chevron)."""
    lines = [
        # Compact centered 11x14 mini Win2000 raised button inside 16x16
        _p(3, 1, 10, 14, "#404040"),
        _p(3, 1, 9, 13, "#FFFFFF"),
        _p(4, 2, 8, 12, "#808080"),
        _p(4, 2, 7, 11, "#D4D0C8"),
    ]
    if direction == "up":
        lines += [
            _p(7, 6, 1, 1, "#000000"),
            _p(6, 7, 3, 1, "#000000"),
            _p(5, 8, 5, 1, "#000000"),
        ]
    elif direction == "down":
        lines += [
            _p(5, 6, 5, 1, "#000000"),
            _p(6, 7, 3, 1, "#000000"),
            _p(7, 8, 1, 1, "#000000"),
        ]
    elif direction == "left":
        lines += [
            _p(6, 7, 1, 1, "#000000"),
            _p(7, 6, 1, 3, "#000000"),
            _p(8, 5, 1, 5, "#000000"),
        ]
    else:
        lines += [
            _p(8, 7, 1, 1, "#000000"),
            _p(7, 6, 1, 3, "#000000"),
            _p(6, 5, 1, 5, "#000000"),
        ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_nav_arrow(direction: str) -> str:
    """Classic Windows 2000 Explorer emerald-green Back/Forward/Up navigation arrow."""
    lines: list[str] = []
    if direction == "left":
        lines = [
            _p(6, 3, 2, 10, "#005018"),
            _p(5, 4, 1, 8, "#005018"),
            _p(4, 5, 1, 6, "#005018"),
            _p(3, 6, 1, 4, "#005018"),
            _p(2, 7, 1, 2, "#005018"),
            _p(8, 6, 6, 4, "#005018"),
            _p(6, 4, 1, 8, "#28B048"),
            _p(5, 5, 1, 6, "#28B048"),
            _p(4, 6, 1, 4, "#28B048"),
            _p(3, 7, 1, 2, "#78E890"),
            _p(7, 7, 6, 2, "#28B048"),
            _p(7, 7, 6, 1, "#78E890"),
        ]
    elif direction == "right":
        lines = [
            _p(8, 3, 2, 10, "#005018"),
            _p(10, 4, 1, 8, "#005018"),
            _p(11, 5, 1, 6, "#005018"),
            _p(12, 6, 1, 4, "#005018"),
            _p(13, 7, 1, 2, "#005018"),
            _p(2, 6, 6, 4, "#005018"),
            _p(9, 4, 1, 8, "#28B048"),
            _p(10, 5, 1, 6, "#28B048"),
            _p(11, 6, 1, 4, "#28B048"),
            _p(12, 7, 1, 2, "#78E890"),
            _p(3, 7, 6, 2, "#28B048"),
            _p(3, 7, 6, 1, "#78E890"),
        ]
    else:  # up
        lines = [
            _p(3, 6, 10, 2, "#005018"),
            _p(4, 5, 8, 1, "#005018"),
            _p(5, 4, 6, 1, "#005018"),
            _p(6, 3, 4, 1, "#005018"),
            _p(7, 2, 2, 1, "#005018"),
            _p(6, 8, 4, 6, "#005018"),
            _p(4, 6, 8, 1, "#28B048"),
            _p(5, 5, 6, 1, "#28B048"),
            _p(6, 4, 4, 1, "#78E890"),
            _p(7, 3, 2, 1, "#78E890"),
            _p(7, 7, 2, 6, "#28B048"),
            _p(7, 7, 1, 6, "#78E890"),
        ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_tab_new() -> str:
    """Classic Windows 2000 raised window tab with bright golden plus sparkle (replaces flat Konsole New Tab)."""
    lines = [
        # Mini raised Win2000 tab card
        _p(1, 4, 13, 10, "#404040"),
        _p(2, 5, 11, 8, "#D4D0C8"),
        _p(2, 5, 11, 1, "#FFFFFF"),
        _p(2, 5, 1, 8, "#FFFFFF"),
        _p(3, 7, 9, 5, "#FFFFFF"),
        _p(3, 7, 9, 1, "#808080"),
        # Top tab lip
        _p(2, 2, 6, 3, "#404040"),
        _p(3, 3, 4, 2, "#F6D45C"),
        _p(3, 3, 4, 1, "#FFF6B8"),
        # Bright emerald + badge in top-right
        _p(10, 1, 5, 5, "#005018"),
        _p(12, 2, 1, 3, "#60E880"),
        _p(11, 3, 3, 1, "#60E880"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_online_accounts() -> str:
    """Classic Windows 2000 Online Accounts icon (Internet globe + classic Win2000 user bust)."""
    lines = [
        # Blue/green Internet globe in upper-left
        _p(3, 1, 6, 10, "#003080"),
        _p(1, 3, 10, 6, "#003080"),
        _p(2, 2, 8, 8, "#2878D8"),
        _p(3, 2, 3, 2, "#98D0FF"),
        _p(2, 4, 3, 3, "#28A840"),
        _p(6, 3, 3, 2, "#28A840"),
        # Classic Win2000 user bust in lower-right
        _p(9, 5, 4, 4, "#404040"),
        _p(10, 6, 2, 2, "#F8D0A0"),
        _p(7, 9, 8, 6, "#404040"),
        _p(8, 10, 6, 4, "#3A6EA5"),
        _p(8, 10, 6, 1, "#A6CAF0"),
        _p(10, 10, 2, 4, "#FFFFFF"),
        _p(10, 11, 2, 2, "#B80000"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_subtle_triangle_right() -> str:
    """Crisp classic Win2000 small black right-pointing triangle (for System Settings sidebar subpages)."""
    lines = [
        _p(6, 4, 1, 8, "#000000"),
        _p(7, 5, 1, 6, "#000000"),
        _p(8, 6, 1, 4, "#000000"),
        _p(9, 7, 1, 2, "#000000"),
    ]
    return svg_doc(16, 16, "\n".join(lines))


def _svg_fallback_folder() -> str:
    """Built-in golden Windows 2000 folder icon fallback when ClassicOS2000 is not yet installed."""
    lines = [
        _p(2, 5, 10, 3, "#806010"),
        _p(3, 6, 8, 2, "#F6D45C"),
        _p(3, 6, 8, 1, "#FFF6B8"),
        _p(1, 8, 30, 19, "#404040"),
        _p(2, 9, 28, 17, "#F6D45C"),
        _p(2, 9, 28, 1, "#FFF6B8"),
        _p(2, 9, 1, 17, "#FFF6B8"),
        _p(29, 9, 1, 17, "#B08018"),
        _p(2, 25, 28, 1, "#B08018"),
        _p(3, 12, 26, 12, "#F2CA44"),
    ]
    return svg_doc(32, 32, "\n".join(lines))


ICON_SEARCH_ROOTS = [
    Path.home() / ".local/share/icons",
    Path("/usr/share/icons"),
]

SIZES = [16, 22, 24, 32, 48, 64]


def _find_real_icon_by_size(
    candidates: list[tuple[str, str, str]],
) -> dict[int, Path]:
    """Locate authentic classic pixel icons across installed Win98/2000 icon themes.

    `candidates` is an ordered list of `(theme_name, subdir, icon_stem)` tuples.
    Returns a map of `{size: Path}` from the first candidate theme that provides the icon.
    """
    for theme_name, subdir, stem in candidates:
        for base in ICON_SEARCH_ROOTS:
            tdir = base / theme_name / subdir
            if not tdir.exists():
                continue
            found: dict[int, Path] = {}
            for sz in SIZES:
                for ext in ("png", "svg"):
                    p = tdir / str(sz) / f"{stem}.{ext}"
                    if p.is_file():
                        found[sz] = p
                        break
            if found:
                return found
            # Check scalable if no fixed-size files exist for this candidate
            for ext in ("svg", "png"):
                p = tdir / "scalable" / f"{stem}.{ext}"
                if p.is_file():
                    return {48: p}
    return {}


def _install_icon(
    icon_dir: Path,
    target_contexts: list[str],
    target_names: list[str],
    real_candidates: list[tuple[str, str, str]],
    fallback_svg: str | None = None,
) -> bool:
    """Install real authentic classic icons at every size, falling back to SVG only if absent."""
    real_by_size = _find_real_icon_by_size(real_candidates)
    if real_by_size:
        avail_sizes = sorted(real_by_size.keys())
        for ctx in target_contexts:
            for sz in SIZES:
                # Pick exact size if available, otherwise closest larger (or largest available)
                if sz in real_by_size:
                    src = real_by_size[sz]
                else:
                    larger = [s for s in avail_sizes if s >= sz]
                    src = real_by_size[larger[0] if larger else avail_sizes[-1]]
                dst_dir = ensure_dir(icon_dir / ctx / str(sz))
                ext = src.suffix.lower()
                for name in target_names:
                    shutil.copy2(src, dst_dir / f"{name}{ext}")
        return True

    if fallback_svg is not None:
        for ctx in target_contexts:
            dst_dir = ensure_dir(icon_dir / ctx / "scalable")
            for name in target_names:
                write_text(dst_dir / f"{name}.svg", fallback_svg)
    return False


def generate_icons(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    theme_id = meta["id"]
    icon_dir = out_root / "icons" / theme_id
    if icon_dir.exists():
        shutil.rmtree(icon_dir)
    ensure_dir(icon_dir)

    contexts = [
        ("places", "Places"),
        ("apps", "Applications"),
        ("categories", "Categories"),
        ("actions", "Actions"),
        ("status", "Status"),
    ]
    dir_entries: list[str] = []
    section_blocks: list[str] = []
    for folder_name, ctx_name in contexts:
        for sz in SIZES:
            ensure_dir(icon_dir / folder_name / str(sz))
            d = f"{folder_name}/{sz}"
            dir_entries.append(d)
            section_blocks.append(f"[{d}]\nSize={sz}\nContext={ctx_name}\nType=Fixed\n")
        ensure_dir(icon_dir / folder_name / "scalable")
        d_sc = f"{folder_name}/scalable"
        dir_entries.append(d_sc)
        section_blocks.append(
            f"[{d_sc}]\nSize=48\nMinSize=8\nMaxSize=256\nContext={ctx_name}\nType=Scalable\n"
        )

    index_theme = (
        f"[Icon Theme]\n"
        f"Name={meta['displayName']}\n"
        f"Comment=Windows 2000 smooth high-color icon theme layering ClassicOS2000 + Redmond97 + SE98\n"
        f"Inherits=ClassicOS2000,Redmond97,SE98,breeze,Adwaita,hicolor\n"
        f"Example=folder\n\n"
        f"Directories={','.join(dir_entries)}\n\n"
        + "\n".join(section_blocks)
    )
    write_text(icon_dir / "index.theme", index_theme)

    # 1. Authentic waving Windows 98/2000 Start flag emblem (real SE98/Redmond97 PNGs first)
    _install_icon(
        icon_dir,
        ["places", "apps"],
        ["start-here", "start-here-kde", "start-here-kde-symbolic", "distributor-logo"],
        [("SE98", "places", "start-here"), ("Redmond97", "places", "start-here")],
        fallback_svg=_svg_start_logo(),
    )

    # 2. Dedicated Win2000 Control Panel & Online Accounts icons (NEVER override preferences-system/preferences-desktop)
    _install_icon(
        icon_dir,
        ["apps", "categories"],
        ["plasma2000-control-panel", "systemsettings"],
        [("Redmond97", "categories", "preferences-system"), ("SE98", "apps", "preferences-system")],
        fallback_svg=_svg_control_panel(),
    )
    _install_icon(
        icon_dir,
        ["apps", "categories"],
        ["preferences-online-accounts", "kcm_kaccounts"],
        [("SE98", "apps", "preferences-desktop-online-accounts"), ("SE98", "apps", "goa-account")],
        fallback_svg=_svg_online_accounts(),
    )

    # 3. Classic golden Windows 2000 folder for Dolphin taskbar/window icon (with built-in fallback)
    classic_folder = Path.home() / ".local/share/icons/ClassicOS2000/places/48/folder.svg"
    for name in ["org.kde.dolphin", "system-file-manager"]:
        if classic_folder.exists():
            shutil.copy2(classic_folder, ensure_dir(icon_dir / "apps" / "scalable") / f"{name}.svg")
        else:
            write_text(icon_dir / "apps" / "scalable" / f"{name}.svg", _svg_fallback_folder())

    # 4. Recognizable Firefox icon
    sys_ff = Path("/usr/share/icons/hicolor/scalable/apps/firefox.svg")
    if sys_ff.exists():
        shutil.copy2(sys_ff, ensure_dir(icon_dir / "apps" / "scalable") / "firefox.svg")

    # 5. Authentic Win98/2000 Session & Power icons (real multi-size SE98/Redmond97 PNGs; SVG fallback only if absent)
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-lock-screen"],
        [("SE98", "actions", "system-lock-screen"), ("Redmond97", "actions", "system-lock-screen")],
        fallback_svg=_svg_lock(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-log-out"],
        [("SE98", "actions", "system-log-out"), ("Redmond97", "actions", "system-log-out")],
        fallback_svg=_svg_logout(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-suspend"],
        [("SE98", "apps", "system-suspend"), ("Redmond97", "apps", "system-suspend"), ("Redmond97", "apps", "gnome-session-suspend")],
        fallback_svg=_svg_sleep(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-suspend-hibernate"],
        [("SE98", "apps", "system-suspend-hibernate"), ("Redmond97", "apps", "system-suspend-hibernate"), ("Redmond97", "apps", "gnome-session-hibernate")],
        fallback_svg=_svg_sleep(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-reboot", "system-reboot-update"],
        [("SE98", "actions", "system-reboot")],
        fallback_svg=_svg_reboot(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-shutdown", "system-shutdown-update"],
        [("Redmond97", "actions", "system-shutdown"), ("SE98", "actions", "system-shutdown")],
        fallback_svg=_svg_shutdown(),
    )

    # 6. Authentic Win98/2000 Dolphin Toolbar & Menu Action icons (real SE98/Redmond97 PNGs; SVG fallback only if absent)
    _install_icon(
        icon_dir,
        ["actions"],
        ["view-split-left-right", "view-split-left-right-symbolic", "view-split-top-bottom"],
        [("SE98", "actions", "view-split-left-right")],
        fallback_svg=_svg_split_view(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["view-list-icons", "view-list-icons-symbolic"],
        [("SE98", "actions", "view-list-icons")],
        fallback_svg=_svg_view_icons(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["view-list-details", "view-list-details-symbolic", "view-list-tree", "view-list-text"],
        [("SE98", "actions", "view-list-details")],
        fallback_svg=_svg_view_details(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["view-sort", "view-sort-symbolic", "view-sort-ascending", "view-sort-descending", "sort-name"],
        [("SE98", "actions", "view-sort"), ("SE98", "actions", "view-sort-ascending"), ("Redmond97", "actions", "view-sort-ascending")],
        fallback_svg=_svg_view_sort(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["view-group", "view-group-symbolic"],
        [("SE98", "actions", "view-group")],
        fallback_svg=_svg_view_group(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["view-preview", "view-preview-symbolic"],
        [("SE98", "actions", "view-preview")],
        fallback_svg=_svg_view_preview(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["application-menu", "application-menu-symbolic", "open-menu", "open-menu-symbolic"],
        [("SE98", "actions", "application-menu"), ("SE98", "actions", "open-menu")],
        fallback_svg=_svg_app_menu(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["bookmarks", "bookmarks-symbolic"],
        [("SE98", "places", "bookmarks"), ("SE98", "places", "folder-favorites")],
        fallback_svg=_svg_bookmarks(),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["go-previous", "go-previous-symbolic"],
        [("SE98", "actions", "go-previous"), ("Redmond97", "actions", "go-previous")],
        fallback_svg=_svg_nav_arrow("left"),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["go-next"],
        [("SE98", "actions", "go-next"), ("Redmond97", "actions", "go-next")],
        fallback_svg=_svg_nav_arrow("right"),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["go-up", "go-up-symbolic"],
        [("SE98", "actions", "go-up"), ("Redmond97", "actions", "go-up")],
        fallback_svg=_svg_nav_arrow("up"),
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["tab-new", "tab-new-background", "tab-new-symbolic"],
        [("SE98", "actions", "tab-new"), ("Redmond97", "actions", "tab-new")],
        fallback_svg=_svg_tab_new(),
    )

    # 7. Authentic Win98/2000 System Tray & StatusNotifierItem icons (real SE98/Redmond97 PNGs; SVG fallback only if absent)
    _install_icon(
        icon_dir,
        ["actions", "status", "apps"],
        ["klipper", "klipper-symbolic"],
        [("SE98", "apps", "klipper"), ("SE98", "actions", "edit-paste"), ("Redmond97", "actions", "edit-paste")],
        fallback_svg=_svg_clipboard_tray(),
    )
    _install_icon(
        icon_dir,
        ["actions", "status", "apps"],
        [
            "brightness-high",
            "brightness-low",
            "video-display-brightness",
            "display-brightness-symbolic",
            "kcm_nightlight",
            "redshift-status-on",
            "redshift-status-off",
        ],
        [("SE98", "status", "brightness-high"), ("SE98", "status", "xfpm-brightness-lcd"), ("Redmond97", "status", "xfpm-brightness-lcd")],
        fallback_svg=_svg_brightness_tray(),
    )
    _install_icon(
        icon_dir,
        ["status", "apps"],
        ["plasma-browser-integration"],
        [("SE98", "apps", "internet-web-browser"), ("Redmond97", "apps", "internet-web-browser")],
        fallback_svg=_svg_globe_browser_tray(),
    )
    _install_icon(
        icon_dir,
        ["status", "apps"],
        [
            "cachy-update",
            "cachy-update_updates-available",
            "cachy-update_updates-available-blue",
            "cachy-update_up-to-date",
            "update-none",
            "update-low",
            "update-medium",
            "update-high",
        ],
        [("SE98", "apps", "system-software-update"), ("Redmond97", "apps", "system-software-update"), ("ClassicOS2000", "apps", "system-software-update")],
        fallback_svg=_svg_windows_update_tray(),
    )

    # 7b. Authentic Win98/2000 OSD, KRunner & Polkit symbolic aliases (prevents Breeze monochrome fallback)
    for vol_name in ("audio-volume-high", "audio-volume-medium", "audio-volume-low", "audio-volume-muted"):
        _install_icon(
            icon_dir,
            ["status", "actions"],
            [f"{vol_name}-symbolic"],
            [("SE98", "status", vol_name), ("Redmond97", "panel", vol_name)],
        )
    _install_icon(
        icon_dir,
        ["status", "actions"],
        ["dialog-password", "dialog-password-symbolic"],
        [("SE98", "status", "dialog-password"), ("Redmond97", "status", "dialog-password")],
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["system-run-symbolic"],
        [("SE98", "actions", "system-run"), ("Redmond97", "actions", "system-run")],
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["edit-find-symbolic", "search-symbolic"],
        [("SE98", "actions", "edit-find"), ("Redmond97", "actions", "edit-find")],
    )
    _install_icon(
        icon_dir,
        ["actions"],
        ["configure-symbolic"],
        [("SE98", "actions", "configure"), ("Redmond97", "actions", "configure")],
    )

    # 8. Legitimate gap / pure UI-chrome SVG primitives (no equivalent exists in ClassicOS2000/Redmond97/SE98)
    chrome_svgs = {
        # No real hidden-files icon exists in ClassicOS2000 / Redmond97 / SE98
        "view-hidden": _svg_view_hidden(),
        "view-hidden-symbolic": _svg_view_hidden(),
        # Subtle classic Win2000 black pixel triangle for System Settings sidebar rows
        "go-next-symbolic": _svg_subtle_triangle_right(),
        # Compact classic Win2000 raised mini-button expander for System Tray
        "arrow-up-symbolic": _svg_tray_expander("up"),
        "arrow-down-symbolic": _svg_tray_expander("down"),
        "arrow-left-symbolic": _svg_tray_expander("left"),
        "arrow-right-symbolic": _svg_tray_expander("right"),
    }
    for name, content in chrome_svgs.items():
        write_text(icon_dir / "actions" / "scalable" / f"{name}.svg", content)

    return icon_dir
