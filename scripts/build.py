#!/usr/bin/env python3
"""Master build script for the Plasma2000 KDE Plasma 6 theme suite."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DIST_DIR, load_tokens
from gen_aurorae import generate_aurorae
from gen_boot_login import generate_boot_login
from gen_colors import generate_color_scheme
from gen_cursors import generate_cursors
from gen_desktop_override import generate_desktop_override
from gen_discord import generate_discord
from gen_firefox import generate_firefox
from gen_gtk import generate_gtk
from gen_hourglass import generate_hourglass
from gen_icons import generate_icons
from gen_kvantum import generate_kvantum
from gen_lockscreen import generate_lockscreen
from gen_logout import generate_logout
from gen_lookandfeel import generate_lookandfeel
from gen_plasma import generate_plasma_theme
from gen_sounds import generate_sounds
from gen_splash import generate_splash
from gen_startmenu import generate_startmenu
from gen_tabbox import generate_tabbox
from gen_taskbar_widgets import generate_taskbar_widgets
from gen_terminals import generate_terminals
from gen_vscode import generate_vscode_theme
from gen_wallpapers import generate_wallpapers


def build(variant: str = "light", clean: bool = False) -> None:
    if clean and DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)

    tokens = load_tokens(variant)
    print(f"Building {tokens['meta']['displayName']} ({variant}) -> {DIST_DIR}")

    colors_path = generate_color_scheme(tokens, DIST_DIR)
    print(f"  [ok] Color scheme:   {colors_path.relative_to(DIST_DIR)}")

    aurorae_dir = generate_aurorae(tokens, DIST_DIR)
    print(f"  [ok] Aurorae deco:   {aurorae_dir.relative_to(DIST_DIR)}")

    plasma_dir = generate_plasma_theme(tokens, DIST_DIR)
    print(f"  [ok] Plasma style:   {plasma_dir.relative_to(DIST_DIR)}")

    start_dir = generate_startmenu(tokens, DIST_DIR)
    print(f"  [ok] Start menu:     {start_dir.relative_to(DIST_DIR)}")

    tb_dirs = generate_taskbar_widgets(tokens, DIST_DIR)
    print(f"  [ok] Taskbar widgets: {', '.join(d.name for d in tb_dirs)}")

    desk_dir = generate_desktop_override(tokens, DIST_DIR)
    if desk_dir is not None:
        print(f"  [ok] Desktop icons:  {desk_dir.relative_to(DIST_DIR)} (zero DropShadow)")

    icons_dir = generate_icons(tokens, DIST_DIR)
    print(f"  [ok] Icon theme:     {icons_dir.relative_to(DIST_DIR)}")

    cur_dir = generate_cursors(tokens, DIST_DIR)
    print(f"  [ok] Cursor theme:   {cur_dir.relative_to(DIST_DIR)}")

    effects_dir = generate_hourglass(tokens, DIST_DIR)
    print(f"  [ok] Hourglass:      {effects_dir.relative_to(DIST_DIR)}")

    wp_dirs = generate_wallpapers(tokens, DIST_DIR)
    print(f"  [ok] Wallpapers:     {len(wp_dirs)} packages (4K 3840x2160)")

    lnf_dir = generate_lookandfeel(tokens, DIST_DIR)
    print(f"  [ok] Global theme:   {lnf_dir.relative_to(DIST_DIR)}")

    splash_dir = generate_splash(tokens, DIST_DIR)
    print(f"  [ok] Boot splash:    {splash_dir.relative_to(DIST_DIR)}")

    lock_dir = generate_lockscreen(tokens, DIST_DIR)
    print(f"  [ok] Lock screen:    {lock_dir.relative_to(DIST_DIR)}")

    logout_dir = generate_logout(tokens, DIST_DIR)
    print(f"  [ok] Logout screen:  {logout_dir.relative_to(DIST_DIR)}")

    tabbox_dir = generate_tabbox(tokens, DIST_DIR)
    print(f"  [ok] Alt+Tab box:    {tabbox_dir.relative_to(DIST_DIR)}")

    sounds_dir = generate_sounds(tokens, DIST_DIR)
    print(f"  [ok] Sound theme:    {sounds_dir.relative_to(DIST_DIR)}")

    sddm_dir, ply_dir = generate_boot_login(tokens, DIST_DIR)
    print(f"  [ok] Login & boot:   {sddm_dir.relative_to(DIST_DIR)}, {ply_dir.relative_to(DIST_DIR)}")

    kv_dir = generate_kvantum(tokens, DIST_DIR)
    print(f"  [ok] Kvantum Qt6:    {kv_dir.relative_to(DIST_DIR)}")

    gtk_dir = generate_gtk(tokens, DIST_DIR)
    print(f"  [ok] GTK 3 & 4:      {gtk_dir.relative_to(DIST_DIR)}")

    term_dirs = generate_terminals(tokens, DIST_DIR)
    print(f"  [ok] Terminals:      {', '.join(term_dirs.keys())} (NT + Paper + CMD)")

    vscode_dir = generate_vscode_theme(tokens, DIST_DIR)
    print(f"  [ok] IDE extension:  {vscode_dir.relative_to(DIST_DIR)}")

    ff_dir = generate_firefox(tokens, DIST_DIR)
    print(f"  [ok] Firefox pack:   {ff_dir.relative_to(DIST_DIR)}")

    discord_dir = generate_discord(tokens, DIST_DIR)
    print(f"  [ok] Discord pack:   {discord_dir.relative_to(DIST_DIR)} (Classic + SlateNight)")

    print("Build complete.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Plasma2000 theme artifacts from design tokens.")
    parser.add_argument("--variant", default="light", help="Token variant to build (default: light)")
    parser.add_argument("--clean", action="store_true", help="Remove existing dist/ before building")
    args = parser.parse_args()
    build(variant=args.variant, clean=args.clean)


if __name__ == "__main__":
    main()
