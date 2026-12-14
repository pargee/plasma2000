"""Generate Plasma2000 themes for Ghostty, Konsole, and Alacritty.

Includes a creatively modernized Windows 2000 developer palette (`Plasma2000-NT`)
tuned for high-legibility multi-color modern CLI/TUI workflows alongside classic
`Plasma2000-Paper` (light) and `Plasma2000-CMD` (pure black NT cmd.exe).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, hex_to_rgb_csv, write_text

PALETTES: dict[str, dict[str, Any]] = {
    "Plasma2000-NT": {
        "description": "Plasma2000 NT Workstation (Modernized Cool Slate & Win2000 Cobalt)",
        "background": "#0C111B",
        "foreground": "#DDE3EC",
        "cursor": "#A6CAF0",
        "cursor_text": "#0C111B",
        "selection_bg": "#1F4A85",
        "selection_fg": "#FFFFFF",
        "ansi": [
            "#1A2233",  # 0  Black (visible slate panel surface for modern TUIs)
            "#E05263",  # 1  Red (crisp crimson-rose for errors & git deletions)
            "#4EC98B",  # 2  Green (emerald-mint for passes & git additions)
            "#E5C06B",  # 3  Yellow (warm Win2000 manila-folder gold)
            "#5B9BF8",  # 4  Blue (Win2000 cobalt-azure — ultra legible on dark slate)
            "#B688F2",  # 5  Magenta (cool periwinkle-violet for headers & types)
            "#4AC6D2",  # 6  Cyan (crisp workstation teal-cyan for paths & flags)
            "#D4D0C8",  # 7  White (exact Windows 2000 stone/putty face!)
            "#6B7A94",  # 8  Bright Black (crisp readable muted comments/metadata)
            "#FF7585",  # 9  Bright Red
            "#72E3A8",  # 10 Bright Green
            "#FFE08A",  # 11 Bright Yellow
            "#A6CAF0",  # 12 Bright Blue (exact Win2000 titlebar sky blue!)
            "#D2B0FF",  # 13 Bright Magenta
            "#7CE3EE",  # 14 Bright Cyan
            "#F7F9FC",  # 15 Bright White
        ],
    },
    "Plasma2000-Paper": {
        "description": "Plasma2000 Classic Paper (High-Contrast Windows 2000 Light)",
        "background": "#FFFFFF",
        "foreground": "#000000",
        "cursor": "#0A246A",
        "cursor_text": "#FFFFFF",
        "selection_bg": "#0A246A",
        "selection_fg": "#FFFFFF",
        "ansi": [
            "#1B1E24",  # 0  Black
            "#B81D24",  # 1  Red
            "#0D7A3A",  # 2  Green
            "#9A6000",  # 3  Ochre / Folder Gold
            "#0A3A9C",  # 4  Win2000 Cobalt Navy
            "#7A28A8",  # 5  Violet
            "#0E7684",  # 6  Cool Cyan-Teal
            "#D4D0C8",  # 7  Win2000 Face Stone
            "#666B75",  # 8  Bright Black
            "#DC2F39",  # 9  Bright Red
            "#16994D",  # 10 Bright Green
            "#B87600",  # 11 Bright Yellow
            "#2A65C8",  # 12 Bright Blue
            "#9A3CD0",  # 13 Bright Magenta
            "#1494A6",  # 14 Bright Cyan
            "#F4F3EF",  # 15 Bright White
        ],
    },
    "Plasma2000-CMD": {
        "description": "Plasma2000 NT Command Prompt (Classic Pure Black Console)",
        "background": "#000000",
        "foreground": "#D4D0C8",
        "cursor": "#FFFFFF",
        "cursor_text": "#000000",
        "selection_bg": "#0A246A",
        "selection_fg": "#FFFFFF",
        "ansi": [
            "#000000",  # 0  Black
            "#C82828",  # 1  Red
            "#18A848",  # 2  Green
            "#C89020",  # 3  Yellow
            "#4A86E8",  # 4  Blue (lifted for 4K clarity)
            "#A848B8",  # 5  Magenta
            "#20A8B8",  # 6  Cyan
            "#D4D0C8",  # 7  Win2000 Stone
            "#707070",  # 8  Bright Black
            "#FF5C5C",  # 9  Bright Red
            "#5CE080",  # 10 Bright Green
            "#FFE066",  # 11 Bright Yellow
            "#A6CAF0",  # 12 Bright Blue
            "#E080F0",  # 13 Bright Magenta
            "#66E0EE",  # 14 Bright Cyan
            "#FFFFFF",  # 15 Bright White
        ],
    },
}


def _write_ghostty(out_root: Path) -> Path:
    ghostty_dir = ensure_dir(out_root / "apps" / "ghostty" / "themes")
    for name, pal in PALETTES.items():
        lines = [f"palette = {i}={col}" for i, col in enumerate(pal["ansi"])]
        lines += [
            f"background = {pal['background']}",
            f"foreground = {pal['foreground']}",
            f"cursor-color = {pal['cursor']}",
            f"cursor-text = {pal['cursor_text']}",
            f"selection-background = {pal['selection_bg']}",
            f"selection-foreground = {pal['selection_fg']}",
        ]
        write_text(ghostty_dir / name, "\n".join(lines) + "\n")

    # Drop-in config snippet enabling Win2000 Aurorae server titlebar + modern NT palette + top tabs
    snippet = """# Plasma2000 Ghostty visual settings
# Include from ~/.config/ghostty/config.ghostty via:
#   config-file = plasma2000.conf

theme = Plasma2000-NT
# Alternative themes:
# theme = Plasma2000-Paper
# theme = Plasma2000-CMD

# Use KDE KWin/Aurorae server-side Windows 2000 titlebar instead of flat GTK CSD
window-decoration = server
gtk-titlebar = false
gtk-tabs-location = top
gtk-wide-tabs = false

# Clean modern developer console ergonomics inside authentic Win2000 chrome
window-padding-x = 8
window-padding-y = 6
cursor-style = block
cursor-style-blink = true
"""
    write_text(out_root / "apps" / "ghostty" / "plasma2000.conf", snippet)
    return out_root / "apps" / "ghostty"


def _write_konsole(out_root: Path) -> Path:
    konsole_dir = ensure_dir(out_root / "konsole")
    for name, pal in PALETTES.items():
        rgb = hex_to_rgb_csv
        sections = [
            f"[Background]\nColor={rgb(pal['background'])}",
            f"[BackgroundFaint]\nColor={rgb(pal['background'])}",
            f"[BackgroundIntense]\nColor={rgb(pal['background'])}",
            f"[Foreground]\nColor={rgb(pal['foreground'])}",
            f"[ForegroundFaint]\nColor={rgb(pal['ansi'][8])}",
            f"[ForegroundIntense]\nBold=true\nColor={rgb(pal['ansi'][15] if not name.endswith('Paper') else pal['foreground'])}",
        ]
        for i in range(8):
            sections.append(f"[Color{i}]\nColor={rgb(pal['ansi'][i])}")
            sections.append(f"[Color{i}Faint]\nColor={rgb(pal['ansi'][i])}")
            sections.append(f"[Color{i}Intense]\nColor={rgb(pal['ansi'][i + 8])}")
        sections.append(
            f"[General]\nBlur=false\nColorRandomization=false\nDescription={pal['description']}\nOpacity=1\nWallpaper="
        )
        write_text(konsole_dir / f"{name}.colorscheme", "\n\n".join(sections) + "\n")
    return konsole_dir


def _write_alacritty(out_root: Path) -> Path:
    ala_dir = ensure_dir(out_root / "apps" / "alacritty")
    names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    for name, pal in PALETTES.items():
        normal_lines = "\n".join(f'{names[i]} = "{pal["ansi"][i]}"' for i in range(8))
        bright_lines = "\n".join(f'{names[i]} = "{pal["ansi"][i + 8]}"' for i in range(8))
        toml = f"""# {pal["description"]}
# Import in ~/.config/alacritty/alacritty.toml via:
#   [general]
#   import = ["~/.config/alacritty/themes/{name}.toml"]

[colors.primary]
background = "{pal["background"]}"
foreground = "{pal["foreground"]}"

[colors.cursor]
text = "{pal["cursor_text"]}"
cursor = "{pal["cursor"]}"

[colors.selection]
text = "{pal["selection_fg"]}"
background = "{pal["selection_bg"]}"

[colors.normal]
{normal_lines}

[colors.bright]
{bright_lines}
"""
        write_text(ala_dir / f"{name}.toml", toml)
    return ala_dir


def generate_terminals(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> dict[str, Path]:
    _ = tokens
    return {
        "ghostty": _write_ghostty(out_root),
        "konsole": _write_konsole(out_root),
        "alacritty": _write_alacritty(out_root),
    }
