"""Shared utilities for Plasma2000 theme generators."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TOKENS_DIR = ROOT / "tokens"
DIST_DIR = ROOT / "dist"


def load_tokens(variant: str = "light") -> dict[str, Any]:
    path = TOKENS_DIR / f"plasma2000-{variant}.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def hex_to_rgb_tuple(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgb_csv(hex_color: str) -> str:
    r, g, b = hex_to_rgb_tuple(hex_color)
    return f"{r},{g},{b}"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_text(path: Path, content: str) -> None:
    ensure_dir(path.parent)
    path.write_text(content, encoding="utf-8")


def write_json(path: Path, data: Any) -> None:
    ensure_dir(path.parent)
    path.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")


def find_real_start_emblem(preferred_size: int = 48) -> Path | None:
    """Return the authentic Windows 98/2000 waving-flag start-here PNG from SE98/Redmond97 if installed."""
    roots = [Path.home() / ".local/share/icons", Path("/usr/share/icons")]
    sizes = [preferred_size, 48, 64, 32, 128]
    for theme in ("SE98", "Redmond97"):
        for base in roots:
            for sz in sizes:
                cand = base / theme / "places" / str(sz) / "start-here.png"
                if cand.is_file():
                    return cand
    return None


def svg_doc(width: int | float, height: int | float, body: str, defs: str = "", extra_attrs: str = "") -> str:
    """Wrap SVG content in a clean Plasma/KSvg-compatible SVG 1.1 document."""
    defs_block = f"  <defs>\n{defs}\n  </defs>\n" if defs.strip() else ""
    attrs = f" {extra_attrs}" if extra_attrs else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}"'
        f'{attrs}>\n'
        f"{defs_block}"
        f"{body}\n"
        "</svg>\n"
    )
