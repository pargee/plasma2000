"""Generate GTK 3 and GTK 4 / libadwaita CSS themes for Plasma2000."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_text


def _common_palette_defs(c: dict[str, str]) -> str:
    return f"""/* Plasma2000 GTK Palette */
@define-color theme_bg_color {c["face"]};
@define-color theme_fg_color {c["text"]};
@define-color theme_base_color {c["viewBg"]};
@define-color theme_text_color {c["text"]};
@define-color theme_selected_bg_color {c["selectionBg"]};
@define-color theme_selected_fg_color {c["selectionText"]};
@define-color insensitive_bg_color {c["face"]};
@define-color insensitive_fg_color {c["textDisabled"]};
@define-color insensitive_base_color {c["face"]};
@define-color borders {c["bevelShadow"]};
@define-color unfocused_borders {c["bevelShadow"]};
@define-color warning_color {c["neutral"]};
@define-color error_color {c["negative"]};
@define-color success_color {c["positive"]};

/* libadwaita / GTK4 semantic colors */
@define-color accent_color {c["selectionBg"]};
@define-color accent_bg_color {c["selectionBg"]};
@define-color accent_fg_color {c["selectionText"]};
@define-color window_bg_color {c["face"]};
@define-color window_fg_color {c["text"]};
@define-color view_bg_color {c["viewBg"]};
@define-color view_fg_color {c["text"]};
@define-color headerbar_bg_color {c["titleActiveStart"]};
@define-color headerbar_fg_color {c["titleActiveText"]};
@define-color headerbar_backdrop_color {c["titleInactiveStart"]};
@define-color headerbar_border_color {c["bevelShadow"]};
@define-color headerbar_shade_color rgba(0, 0, 0, 0);
@define-color card_bg_color {c["face"]};
@define-color card_fg_color {c["text"]};
@define-color card_shade_color rgba(0, 0, 0, 0);
@define-color dialog_bg_color {c["face"]};
@define-color dialog_fg_color {c["text"]};
@define-color popover_bg_color {c["face"]};
@define-color popover_fg_color {c["text"]};
@define-color popover_shade_color rgba(0, 0, 0, 0);
@define-color sidebar_bg_color {c["face"]};
@define-color sidebar_fg_color {c["text"]};
@define-color shade_color rgba(0, 0, 0, 0);
"""


def _gtk3_css(c: dict[str, str]) -> str:
    bevel_out = (
        f"inset 1px 1px 0 {c['bevelHighlight']}, "
        f"inset -1px -1px 0 {c['bevelDark']}, "
        f"inset 2px 2px 0 {c['bevelLight']}, "
        f"inset -2px -2px 0 {c['bevelShadow']}"
    )
    bevel_in = (
        f"inset 1px 1px 0 {c['bevelDark']}, "
        f"inset -1px -1px 0 {c['bevelHighlight']}, "
        f"inset 2px 2px 0 {c['bevelShadow']}, "
        f"inset -2px -2px 0 {c['bevelLight']}"
    )
    field_in = (
        f"inset 1px 1px 0 {c['bevelShadow']}, "
        f"inset -1px -1px 0 {c['bevelHighlight']}, "
        f"inset 2px 2px 0 {c['bevelDark']}, "
        f"inset -2px -2px 0 {c['bevelLight']}"
    )
    win_out = (
        f"inset 1px 1px 0 {c['bevelLight']}, "
        f"inset -1px -1px 0 {c['bevelDark']}, "
        f"inset 2px 2px 0 {c['bevelHighlight']}, "
        f"inset -2px -2px 0 {c['bevelShadow']}"
    )
    return _common_palette_defs(c) + f"""
* {{
    border-radius: 0px;
    -gtk-icon-shadow: none;
    text-shadow: none;
    -gtk-outline-radius: 0px;
}}

/* Eliminate blurry GTK CSD window & popup menu shadows and rounded corners globally
   (critical for Electron / Antigravity IDE native GTK3 menus & windows) */
decoration,
decoration:backdrop,
window.popup decoration,
window.popup > decoration,
window.background.popup decoration,
.csd decoration {{
    box-shadow: none;
    margin: 0px;
    border-radius: 0px;
    border: none;
}}

window.popup,
window.popup *,
window.background.popup,
window.background.popup *,
window.csd,
window.csd *,
.csd,
.csd *,
menu,
menu *,
menubar,
menubar *,
menuitem,
menuitem *,
popover,
popover * {{
    border-radius: 0px;
}}

window, dialog, .background {{
    background-color: {c["face"]};
    color: {c["text"]};
}}

/* CSD Headerbar (Win2000 cool navy-to-sky gradient for apps that force CSD) */
headerbar {{
    background-image: linear-gradient(to right, {c["titleActiveStart"]}, {c["titleActiveEnd"]});
    color: {c["titleActiveText"]};
    min-height: 26px;
    padding: 2px 4px;
    border-bottom: 1px solid {c["bevelShadow"]};
    box-shadow: inset 0 1px 0 {c["bevelHighlight"]};
}}

headerbar:backdrop {{
    background-image: linear-gradient(to right, {c["titleInactiveStart"]}, {c["titleInactiveEnd"]});
    color: {c["titleInactiveText"]};
}}

headerbar .title {{
    font-weight: bold;
    color: inherit;
}}

headerbar button {{
    background-color: {c["face"]};
    color: {c["text"]};
    min-width: 18px;
    min-height: 18px;
    padding: 1px 4px;
    border: none;
    box-shadow: {bevel_out};
}}

headerbar button:hover {{
    background-color: {c["faceHover"]};
}}

headerbar button:active, headerbar button:checked {{
    background-color: {c["facePressed"]};
    box-shadow: {bevel_in};
}}

/* Standard Push Buttons */
button {{
    background-color: {c["face"]};
    background-image: none;
    color: {c["text"]};
    border: none;
    padding: 4px 10px;
    min-height: 22px;
    box-shadow: {bevel_out};
}}

button:hover {{
    background-color: {c["faceHover"]};
}}

button:active, button:checked {{
    background-color: {c["facePressed"]};
    box-shadow: {bevel_in};
}}

button:disabled {{
    color: {c["textDisabled"]};
}}

button.flat {{
    background-color: transparent;
    box-shadow: none;
}}

button.flat:hover {{
    background-color: {c["face"]};
    box-shadow: inset 1px 1px 0 {c["bevelHighlight"]}, inset -1px -1px 0 {c["bevelShadow"]};
}}

button.flat:active, button.flat:checked {{
    background-color: {c["facePressed"]};
    box-shadow: inset 1px 1px 0 {c["bevelShadow"]}, inset -1px -1px 0 {c["bevelHighlight"]};
}}

/* Sunken Text Inputs & Views */
entry, spinbutton, textview, textview text {{
    background-color: {c["viewBg"]};
    color: {c["text"]};
    border: none;
    padding: 4px 6px;
    box-shadow: {field_in};
}}

entry:focus {{
    box-shadow: inset 1px 1px 0 {c["focus"]}, inset -1px -1px 0 {c["bevelHighlight"]}, inset 2px 2px 0 {c["bevelDark"]}, inset -2px -2px 0 {c["bevelLight"]};
}}

treeview.view, list, iconview {{
    background-color: {c["viewBg"]};
    color: {c["text"]};
}}

treeview.view:selected, list row:selected, selection {{
    background-color: {c["selectionBg"]};
    color: {c["selectionText"]};
}}

/* Menus & Popovers */
menubar {{
    background-color: {c["face"]};
    color: {c["text"]};
    border-bottom: 1px solid {c["bevelShadow"]};
    box-shadow: inset 0 -1px 0 {c["bevelHighlight"]};
}}

menubar > menuitem {{
    padding: 3px 8px;
}}

menubar > menuitem:hover {{
    background-color: {c["selectionBg"]};
    color: {c["selectionText"]};
}}

menu,
.menu,
.context-menu,
popover,
popover.background {{
    background-color: {c["face"]};
    color: {c["text"]};
    padding: 3px;
    margin: 0px;
    border: none;
    border-radius: 0px;
    box-shadow: {win_out};
}}

menu menuitem,
.menu menuitem,
.context-menu menuitem {{
    padding: 3px 10px;
    min-height: 18px;
    border-radius: 0px;
}}

menu menuitem:hover,
.menu menuitem:hover,
.context-menu menuitem:hover {{
    background-color: {c["selectionBg"]};
    color: {c["selectionText"]};
}}

separator {{
    background-color: {c["bevelShadow"]};
    min-height: 1px;
    min-width: 1px;
    box-shadow: 0 1px 0 {c["bevelHighlight"]};
}}

/* Tabs */
notebook > header {{
    background-color: {c["face"]};
}}

notebook > header tab {{
    background-color: {c["faceAlt"]};
    color: {c["text"]};
    padding: 4px 10px;
    margin-right: 1px;
    box-shadow: inset 1px 1px 0 {c["bevelHighlight"]}, inset -1px 0 0 {c["bevelDark"]}, inset 2px 2px 0 {c["bevelLight"]}, inset -2px 0 0 {c["bevelShadow"]};
}}

notebook > header tab:checked {{
    background-color: {c["face"]};
    margin-bottom: -2px;
    padding-bottom: 6px;
}}

notebook > stack {{
    background-color: {c["face"]};
    box-shadow: {bevel_out};
}}

/* Checkboxes & Radio Buttons */
checkbutton check, radiobutton radio {{
    background-color: {c["viewBg"]};
    color: {c["text"]};
    min-width: 13px;
    min-height: 13px;
    border: none;
    box-shadow: {field_in};
}}

radiobutton radio {{
    border-radius: 999px;
}}

/* Classic 16px Scrollbars */
scrollbar {{
    background-color: {c["bevelLight"]};
    border: none;
}}

scrollbar slider {{
    background-color: {c["face"]};
    min-width: 14px;
    min-height: 24px;
    margin: 0px;
    box-shadow: {bevel_out};
}}

scrollbar slider:hover {{
    background-color: {c["faceHover"]};
}}

scrollbar button {{
    min-width: 14px;
    min-height: 14px;
    padding: 0px;
}}

/* Progress & Scale */
progressbar trough {{
    background-color: {c["face"]};
    min-height: 14px;
    box-shadow: inset 1px 1px 0 {c["bevelShadow"]}, inset -1px -1px 0 {c["bevelHighlight"]};
}}

progressbar progress {{
    background-color: {c["selectionBg"]};
}}

scale trough {{
    background-color: {c["face"]};
    min-height: 4px;
    box-shadow: {field_in};
}}

scale slider {{
    background-color: {c["face"]};
    min-width: 11px;
    min-height: 20px;
    box-shadow: {bevel_out};
}}

/* Iconic Win2000 Pale-Yellow Tooltips */
tooltip, tooltip.background {{
    background-color: {c["tooltipBg"]};
    color: {c["tooltipText"]};
    border: 1px solid {c["tooltipBorder"]};
    box-shadow: none;
}}

tooltip label {{
    color: {c["tooltipText"]};
    padding: 2px 5px;
}}
"""


def _gtk4_css(c: dict[str, str]) -> str:
    bevel_out = (
        f"inset 1px 1px 0 {c['bevelHighlight']}, "
        f"inset -1px -1px 0 {c['bevelDark']}, "
        f"inset 2px 2px 0 {c['bevelLight']}, "
        f"inset -2px -2px 0 {c['bevelShadow']}"
    )
    bevel_in = (
        f"inset 1px 1px 0 {c['bevelDark']}, "
        f"inset -1px -1px 0 {c['bevelHighlight']}, "
        f"inset 2px 2px 0 {c['bevelShadow']}, "
        f"inset -2px -2px 0 {c['bevelLight']}"
    )
    field_in = (
        f"inset 1px 1px 0 {c['bevelShadow']}, "
        f"inset -1px -1px 0 {c['bevelHighlight']}, "
        f"inset 2px 2px 0 {c['bevelDark']}, "
        f"inset -2px -2px 0 {c['bevelLight']}"
    )
    win_out = (
        f"inset 1px 1px 0 {c['bevelLight']}, "
        f"inset -1px -1px 0 {c['bevelDark']}, "
        f"inset 2px 2px 0 {c['bevelHighlight']}, "
        f"inset -2px -2px 0 {c['bevelShadow']}"
    )
    return _common_palette_defs(c) + f"""
* {{
    border-radius: 0px;
    outline-radius: 0px;
}}

window,
window.csd,
window.csd *,
.background {{
    background-color: {c["face"]};
    color: {c["text"]};
    border-radius: 0px;
    box-shadow: none;
}}

headerbar {{
    background-image: linear-gradient(to right, {c["titleActiveStart"]}, {c["titleActiveEnd"]});
    color: {c["titleActiveText"]};
    min-height: 26px;
    padding: 2px 4px;
    border-bottom: 1px solid {c["bevelShadow"]};
    box-shadow: none;
}}

headerbar:backdrop {{
    background-image: linear-gradient(to right, {c["titleInactiveStart"]}, {c["titleInactiveEnd"]});
    color: {c["titleInactiveText"]};
}}

/* Libadwaita / Ghostty Tab Bar: authentic squared Win2000 property-sheet tabs! */
tabbar,
tabbar .box,
tabbar tabbox {{
    background-color: #C2BEB6;
    color: {c["text"]};
    border-bottom: 1px solid {c["bevelHighlight"]};
    box-shadow: none;
    padding: 2px 2px 0px 2px;
    min-height: 26px;
}}

tabbar tabbox tab {{
    background-color: #C4C0B8;
    color: {c["textMuted"]};
    border: none;
    border-radius: 0px;
    margin: 2px 1px 0px 1px;
    padding: 2px 8px;
    min-height: 22px;
    box-shadow:
        inset 1px 1px 0 {c["bevelLight"]},
        inset -1px 0px 0 {c["bevelDark"]},
        inset -2px 0px 0 {c["bevelShadow"]};
}}

tabbar tabbox tab:hover:not(:selected) {{
    background-color: {c["faceHover"]};
    color: {c["text"]};
}}

tabbar tabbox tab:selected {{
    background-color: {c["face"]};
    color: {c["text"]};
    font-weight: bold;
    margin: 0px 1px 0px 1px;
    box-shadow:
        inset 0px 2px 0 {c["titleActiveStart"]},
        inset 1px 0px 0 {c["bevelHighlight"]},
        inset 2px 0px 0 {c["bevelLight"]},
        inset -1px 0px 0 {c["bevelDark"]},
        inset -2px 0px 0 {c["bevelShadow"]};
}}

tabbar tabbox tab button {{
    min-width: 16px;
    min-height: 16px;
    padding: 0px;
    margin-left: 4px;
    box-shadow: none;
    background-color: transparent;
}}

tabbar tabbox tab button:hover {{
    background-color: {c["faceHover"]};
    box-shadow: inset 1px 1px 0 {c["bevelHighlight"]}, inset -1px -1px 0 {c["bevelShadow"]};
}}

button {{
    background-color: {c["face"]};
    background-image: none;
    color: {c["text"]};
    border: none;
    padding: 4px 10px;
    box-shadow: {bevel_out};
}}

button:hover {{
    background-color: {c["faceHover"]};
}}

button:active, button:checked {{
    background-color: {c["facePressed"]};
    box-shadow: {bevel_in};
}}

button.flat {{
    background-color: transparent;
    box-shadow: none;
}}

button.flat:hover {{
    background-color: {c["face"]};
    box-shadow: inset 1px 1px 0 {c["bevelHighlight"]}, inset -1px -1px 0 {c["bevelShadow"]};
}}

entry, textview, searchentry {{
    background-color: {c["viewBg"]};
    color: {c["text"]};
    border: none;
    box-shadow: {field_in};
}}

popover,
popover > arrow,
popover > contents {{
    background-color: {c["face"]};
    color: {c["text"]};
    border: none;
    border-radius: 0px;
    box-shadow: {win_out};
    padding: 3px;
}}

popover.menu > contents {{
    padding: 3px;
}}

popover.menu modelbutton,
modelbutton {{
    border-radius: 0px;
    min-height: 22px;
    padding: 2px 10px;
}}

listview row:selected,
modelbutton:hover,
modelbutton:focus {{
    background-color: {c["selectionBg"]};
    color: {c["selectionText"]};
}}

scrollbar {{
    background-color: {c["bevelLight"]};
}}

scrollbar > range > trough > slider {{
    background-color: {c["face"]};
    min-width: 14px;
    min-height: 24px;
    box-shadow: {bevel_out};
}}

tooltip {{
    background-color: {c["tooltipBg"]};
    color: {c["tooltipText"]};
    border: 1px solid {c["tooltipBorder"]};
    box-shadow: none;
}}
"""


def generate_gtk(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    theme_id = meta["id"]
    gtk_dir = ensure_dir(out_root / "themes" / theme_id)

    index_theme = f"""[Desktop Entry]
Type=X-GNOME-Metatheme
Name={meta["displayName"]}
Comment={meta["description"]}
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={theme_id}
IconTheme={theme_id}
"""
    write_text(gtk_dir / "index.theme", index_theme)
    write_text(gtk_dir / "gtk-3.0" / "gtk.css", _gtk3_css(c))
    write_text(gtk_dir / "gtk-4.0" / "gtk.css", _gtk4_css(c))
    return gtk_dir
