"""Generate Firefox Windows 2000 userChrome.css pack for Plasma2000 (Firefox 130+ / 162+)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_text


def generate_firefox(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    c = tokens["colors"]
    ff_dir = ensure_dir(out_root / "apps" / "firefox")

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

    css = f"""/* Plasma2000 Classic Windows 2000 Firefox userChrome.css
 * Crisp 0px-radius 3D beveled Windows 2000 chrome for Firefox 130+ / 162+:
 * - Warm Win2000 #D4D0C8 chrome + #0A246A active navy + #404040 bevel dark shadows
 * - Squared URL bar, search bar, tabs, toolbar buttons, hamburger panel, & submenus
 * - Distinct raised active tab merging into #nav-bar vs recessed inactive tabs
 */

:root {{
    --toolbar-bgcolor: {c["face"]} !important;
    --toolbar-color: {c["text"]} !important;
    --lwt-accent-color: {c["face"]} !important;
    --lwt-text-color: {c["text"]} !important;
    --chrome-content-separator-color: {c["bevelShadow"]} !important;
    --toolbar-field-background-color: {c["viewBg"]} !important;
    --toolbar-field-color: {c["text"]} !important;
    --toolbar-field-focus-background-color: {c["viewBg"]} !important;
    --toolbar-field-focus-color: {c["text"]} !important;
    --toolbar-field-border-color: transparent !important;
    --toolbar-field-focus-border-color: transparent !important;
    --toolbar-field-border-radius: 0px !important;
    --border-radius-small: 0px !important;
    --border-radius-medium: 0px !important;
    --border-radius-circle: 0px !important;
    --arrowpanel-background: {c["face"]} !important;
    --arrowpanel-color: {c["text"]} !important;
    --arrowpanel-border-color: {c["bevelDark"]} !important;
    --panel-background: {c["face"]} !important;
    --panel-color: {c["text"]} !important;
    --panel-border-color: {c["bevelDark"]} !important;
    --panel-border-radius: 0px !important;
    --menu-background-color: {c["face"]} !important;
    --menu-color: {c["text"]} !important;
    --menu-border-color: {c["bevelDark"]} !important;
    --menuitem-border-radius: 0px !important;
    --tab-border-radius: 0px !important;
    --tab-block-margin: 0px !important;
    --toolbarbutton-border-radius: 0px !important;
    --urlbar-icon-border-radius: 0px !important;
    --urlbar-box-bgcolor: {c["face"]} !important;
    --urlbar-box-hover-bgcolor: {c["faceHover"]} !important;
    --arrowpanel-border-radius: 0px !important;
    --panel-shadow: none !important;
    --tab-shadow: none !important;
    --urlbar-box-shadow: none !important;
    --focus-outline-color: {c["focus"]} !important;
}}

/* Uniform crisp Windows-style UI font + 0px corners + zero blurry shadows */
#navigator-toolbox,
#navigator-toolbox *,
menupopup,
menupopup *,
panel,
panel *,
tooltip,
findbar,
findbar *,
#sidebar-box,
#sidebar-box * {{
    font-family: "Liberation Sans", "Noto Sans", sans-serif !important;
    border-radius: 0px !important;
    text-shadow: none !important;
}}

#main-window,
#navigator-toolbox,
#TabsToolbar,
#nav-bar,
#PersonalToolbar,
#toolbar-menubar,
menupopup,
panel,
.tab-background,
#urlbar,
#urlbar-background,
.urlbar-background,
#urlbar-input-container,
.urlbar-input-box,
.urlbarView,
.urlbarView-row,
.urlbarView-row-inner,
#identity-box,
#identity-icon-box,
#tracking-protection-icon-container,
.urlbar-page-action,
.urlbar-icon,
#appMenu-popup,
panelview,
.panel-subview-body,
toolbarbutton,
toolbarbutton .toolbarbutton-icon {{
    border-radius: 0px !important;
    box-shadow: none !important;
}}

/* Clean unified chrome container — Win2000 #D4D0C8 with crisp bottom groove */
#navigator-toolbox {{
    background-color: {c["face"]} !important;
    border: none !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    padding: 0px !important;
}}

/* Classic Menubar (Alt or always-on File/Edit/View/History/Bookmarks/Tools/Help) */
#toolbar-menubar {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    box-shadow: inset 0 -1px 0 {c["bevelHighlight"]} !important;
    padding: 1px 2px !important;
}}

#main-menubar > menu {{
    color: {c["text"]} !important;
    padding: 2px 6px !important;
}}

#main-menubar > menu:is(:hover, [_moz-menuactive="true"], [open="true"]) {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

#TabsToolbar {{
    background-color: #C2BEB6 !important;
    color: {c["text"]} !important;
    border: none !important;
    border-bottom: 1px solid {c["bevelHighlight"]} !important;
    padding: 3px 4px 0px 4px !important;
}}

#nav-bar {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    padding: 3px 4px !important;
}}

#PersonalToolbar {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-top: 1px solid {c["bevelHighlight"]} !important;
    padding: 2px 4px !important;
}}

/* Remove Firefox's stray tab separators & titlebar spacers */
.tabbrowser-tab::after,
.tabbrowser-tab::before,
.titlebar-spacer {{
    display: none !important;
}}

/* Classic Win2000 Property-Sheet Tabs */
.tabbrowser-tab {{
    color: #262522 !important;
    padding-inline: 1px !important;
    margin: 0px !important;
    font-size: 12px !important;
}}

.tabbrowser-tab .tab-background {{
    background-color: #C4C0B8 !important;
    margin: 3px 0px 0px 0px !important;
    padding: 0px !important;
    border: none !important;
    outline: none !important;
    box-shadow:
        inset 1px 1px 0 {c["bevelLight"]},
        inset -1px 0px 0 {c["bevelDark"]},
        inset -2px 0px 0 {c["bevelShadow"]} !important;
}}

.tabbrowser-tab:hover:not([selected]):not([selected="true"]) .tab-background {{
    background-color: {c["faceHover"]} !important;
}}

.tabbrowser-tab:is([selected], [selected="true"]) {{
    color: {c["text"]} !important;
    position: relative !important;
    z-index: 3 !important;
}}

.tabbrowser-tab:is([selected], [selected="true"]) .tab-background {{
    background-color: {c["face"]} !important;
    margin: 0px 0px -1px 0px !important;
    padding: 0px !important;
    border: none !important;
    outline: none !important;
    box-shadow:
        inset 1px 1px 0 {c["bevelHighlight"]},
        inset 2px 2px 0 {c["bevelLight"]},
        inset -1px 0px 0 {c["bevelDark"]},
        inset -2px 0px 0 {c["bevelShadow"]} !important;
}}

.tabbrowser-tab:is([selected], [selected="true"]) .tab-label {{
    font-weight: 700 !important;
    color: {c["text"]} !important;
}}

/* Iconic Win2000 Sunken White Address Bar & Search Box (Firefox 130–162+) */
#urlbar {{
    border: none !important;
    background: transparent !important;
    font-size: 12.5px !important;
    --urlbar-min-height: 28px !important;
}}

#urlbar-background,
.urlbar-background,
#urlbar[breakout] > #urlbar-background,
#urlbar[breakout] > .urlbar-background,
#urlbar[open] > #urlbar-background,
#urlbar[open] > .urlbar-background,
#searchbar {{
    background-color: {c["viewBg"]} !important;
    border: none !important;
    outline: none !important;
    border-radius: 0px !important;
    box-shadow: {field_in} !important;
}}

#urlbar:is([focused], [focused="true"]) > #urlbar-background,
#urlbar:is([focused], [focused="true"]) > .urlbar-background,
#searchbar:focus-within {{
    background-color: {c["viewBg"]} !important;
    box-shadow:
        inset 1px 1px 0 {c["focus"]},
        inset -1px -1px 0 {c["bevelHighlight"]},
        inset 2px 2px 0 {c["bevelDark"]},
        inset -2px -2px 0 {c["bevelLight"]} !important;
}}

#urlbar-input-container {{
    padding: 2px 4px !important;
    border: none !important;
    border-radius: 0px !important;
    background: transparent !important;
}}

#identity-box {{
    margin-inline-end: 4px !important;
    border-inline-end: 1px solid {c["bevelShadow"]} !important;
}}

.urlbarView {{
    background-color: {c["viewBg"]} !important;
    border-top: 1px solid {c["bevelShadow"]} !important;
    margin-inline: 2px !important;
}}

.urlbarView-row:is([selected], [aria-selected="true"]) {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

.urlbarView-row:is([selected], [aria-selected="true"]) * {{
    color: {c["selectionText"]} !important;
}}

/* Classic flat Win2000 toolbar buttons -> 1px 3D bevel on hover, sunken on click */
toolbarbutton.toolbarbutton-1 {{
    border: none !important;
    padding: 2px !important;
}}

toolbarbutton.toolbarbutton-1 > .toolbarbutton-icon,
toolbarbutton.toolbarbutton-1 > .toolbarbutton-badge-stack {{
    border-radius: 0px !important;
    background: transparent !important;
}}

toolbarbutton.toolbarbutton-1:not([disabled="true"]):hover {{
    background-color: {c["face"]} !important;
    box-shadow: inset 1px 1px 0 {c["bevelHighlight"]}, inset -1px -1px 0 {c["bevelShadow"]} !important;
}}

toolbarbutton.toolbarbutton-1:not([disabled="true"]):is(:active, [open="true"]) {{
    background-color: {c["facePressed"]} !important;
    box-shadow: inset 1px 1px 0 {c["bevelShadow"]}, inset -1px -1px 0 {c["bevelHighlight"]} !important;
}}

/* Menus, Submenus, Context Menus & Hamburger AppMenu Panel */
menupopup,
panel[type="arrow"] {{
    --panel-background: {c["face"]} !important;
    --panel-color: {c["text"]} !important;
    --panel-border-color: {c["bevelDark"]} !important;
    --panel-border-radius: 0px !important;
    --panel-shadow: none !important;
}}

menupopup::part(content),
panel::part(content) {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-radius: 0px !important;
    box-shadow: {win_out} !important;
    padding: 3px !important;
}}

panelview,
#appMenu-mainView,
.panel-subview-body,
.panel-header {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
}}

menupopup menuitem,
menupopup menu,
.subviewbutton {{
    border-radius: 0px !important;
    color: {c["text"]} !important;
}}

menuitem[_moz-menuactive="true"],
menu[_moz-menuactive="true"],
.subviewbutton:not([disabled="true"]):hover {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

menuseparator,
toolbarseparator {{
    appearance: none !important;
    border: none !important;
    border-top: 1px solid {c["bevelShadow"]} !important;
    border-bottom: 1px solid {c["bevelHighlight"]} !important;
    margin: 3px 2px !important;
}}

/* Sidebar (Bookmarks / History / Tabs) */
#sidebar-box {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-right: 2px solid {c["bevelShadow"]} !important;
}}

#sidebar-header {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    font-weight: bold !important;
}}

/* Findbar */
findbar {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-top: 2px solid {c["bevelHighlight"]} !important;
}}

.findbar-textbox {{
    background-color: {c["viewBg"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: {field_in} !important;
}}

findbar toolbarbutton {{
    box-shadow: {bevel_out} !important;
}}

findbar toolbarbutton:active {{
    box-shadow: {bevel_in} !important;
}}
"""
    write_text(ff_dir / "userChrome.css", css)

    readme = """Plasma2000 Firefox Theme Pack
=============================

Run `./install.sh --firefox` to install userChrome.css and automatically enable:
  - toolkit.legacyUserProfileCustomizations.stylesheets = true
  - browser.tabs.inTitlebar = 0 (native KWin Aurorae Windows 2000 titlebar)

Then restart Firefox to apply.
"""
    write_text(ff_dir / "README.txt", readme)
    return ff_dir
