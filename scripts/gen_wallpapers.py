"""Generate crisp 4K (3840x2160) KDE Plasma 6 wallpaper packages for Plasma2000."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from common import DIST_DIR, ensure_dir, hex_to_rgb_tuple, write_json

W, H = 3840, 2160


def _write_wallpaper_pkg(
    out_root: Path,
    pkg_id: str,
    name: str,
    img: Image.Image,
    author: str,
    license_id: str,
) -> Path:
    pkg_dir = ensure_dir(out_root / "wallpapers" / pkg_id)
    img_dir = ensure_dir(pkg_dir / "contents" / "images")
    img_path = img_dir / f"{W}x{H}.png"
    img.save(img_path, format="PNG", optimize=True)

    metadata = {
        "KPlugin": {
            "Authors": [{"Name": author}],
            "Id": pkg_id,
            "License": license_id,
            "Name": name,
        }
    }
    write_json(pkg_dir / "metadata.json", metadata)
    return pkg_dir


def _make_classic_blue(tokens: dict[str, Any]) -> Image.Image:
    """Authentic Windows 2000 Professional solid slate-blue desktop (#3A6EA5)."""
    rgb = hex_to_rgb_tuple(tokens["colors"]["desktopBlue"])
    return Image.new("RGB", (W, H), rgb)


def _make_blue_grid(tokens: dict[str, Any]) -> Image.Image:
    """Modern-retro 4K Windows 2000 slate blue with a crisp subtle 32px technical pixel grid."""
    base = np.array(hex_to_rgb_tuple(tokens["colors"]["desktopBlue"]), dtype=np.float32)
    yy = np.linspace(1.04, 0.90, H, dtype=np.float32)[:, None, None]
    xx = np.linspace(1.02, 0.94, W, dtype=np.float32)[None, :, None]
    arr = np.clip(base * yy * xx, 0, 255).astype(np.uint8)

    minor_y = np.arange(0, H, 32)
    minor_x = np.arange(0, W, 32)
    arr[minor_y, :, :] = np.clip(arr[minor_y, :, :].astype(np.int16) + 7, 0, 255).astype(np.uint8)
    arr[:, minor_x, :] = np.clip(arr[:, minor_x, :].astype(np.int16) + 7, 0, 255).astype(np.uint8)

    major_y = np.arange(0, H, 128)
    major_x = np.arange(0, W, 128)
    arr[major_y, :, :] = np.clip(arr[major_y, :, :].astype(np.int16) + 9, 0, 255).astype(np.uint8)
    arr[:, major_x, :] = np.clip(arr[:, major_x, :].astype(np.int16) + 9, 0, 255).astype(np.uint8)

    return Image.fromarray(arr, mode="RGB")


def _make_win2000_clouds() -> Image.Image:
    """Clean-room procedural Windows 2000 cooler cerulean sky & cumulus clouds at 4K."""
    rw, rh = 960, 540
    y = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None]

    # Cooler Windows 2000 cobalt-to-sky gradient
    top_col = np.array([52, 102, 168], dtype=np.float32)
    bot_col = np.array([154, 196, 236], dtype=np.float32)
    sky = top_col * (1.0 - y[..., None]) + bot_col * y[..., None]

    rng = np.random.default_rng(20000217)
    cloud = np.zeros((rh, rw), dtype=np.float32)
    weights = [(6, 4, 0.50), (12, 8, 0.27), (24, 16, 0.14), (48, 32, 0.06), (96, 64, 0.03)]
    for gx, gy, weight in weights:
        grid = rng.random((gy + 1, gx + 1), dtype=np.float32)
        grid_img = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize(
            (rw, rh), resample=Image.Resampling.BICUBIC
        )
        cloud += (np.asarray(grid_img, dtype=np.float32) / 255.0) * weight

    density = np.clip((cloud - 0.45) / 0.27, 0.0, 1.0)
    density = density * density * (3.0 - 2.0 * density)

    shadow_src = np.roll(density, shift=-10, axis=0)
    shade = np.clip(shadow_src - density * 0.5, 0.0, 1.0)

    cloud_bright = np.array([250, 252, 255], dtype=np.float32)
    cloud_shadow = np.array([188, 206, 228], dtype=np.float32)
    cloud_col = cloud_bright * (1.0 - shade[..., None] * 0.55) + cloud_shadow * (shade[..., None] * 0.55)

    comp = sky * (1.0 - density[..., None]) + cloud_col * density[..., None]
    img_small = Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8), mode="RGB")
    return img_small.resize((W, H), resample=Image.Resampling.BICUBIC)


def _make_slate_weave() -> Image.Image:
    """Crisp Windows 2000 workstation subtle geometric slate-blue weave."""
    tile = np.zeros((32, 32, 3), dtype=np.uint8)
    base = np.array([50, 88, 132], dtype=np.uint8)
    hi = np.array([66, 106, 152], dtype=np.uint8)
    lo = np.array([38, 70, 108], dtype=np.uint8)
    tile[:, :] = base
    tile[0, :] = hi
    tile[:, 0] = hi
    tile[31, :] = lo
    tile[:, 31] = lo
    tile[16, 1:31] = lo
    tile[17, 1:31] = hi
    tile[1:16, 16] = lo
    tile[1:16, 17] = hi
    tile[18:31, 8] = lo
    tile[18:31, 9] = hi
    tile[18:31, 24] = lo
    tile[18:31, 25] = hi

    tiled = np.tile(tile, (H // 32 + 1, W // 32 + 1, 1))[:H, :W, :]
    return Image.fromarray(tiled, mode="RGB")


def generate_wallpapers(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> list[Path]:
    meta = tokens["meta"]
    theme_id = meta["id"]
    author = meta["author"]
    lic = meta["license"]
    paths = [
        _write_wallpaper_pkg(out_root, f"{theme_id}-Blue", f"{theme_id} Classic Slate Blue", _make_classic_blue(tokens), author, lic),
        _write_wallpaper_pkg(out_root, f"{theme_id}-BlueGrid", f"{theme_id} Slate Grid (4K)", _make_blue_grid(tokens), author, lic),
        _write_wallpaper_pkg(out_root, f"{theme_id}-Clouds", f"{theme_id} Cerulean Clouds", _make_win2000_clouds(), author, lic),
        _write_wallpaper_pkg(out_root, f"{theme_id}-Tiles", f"{theme_id} Workstation Weave", _make_slate_weave(), author, lic),
    ]
    return paths
