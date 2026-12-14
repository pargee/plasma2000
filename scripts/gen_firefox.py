"""Generate authentic Firefox 1.5 / Windows 2000 userChrome.css pack for Plasma2000 (Firefox 130–162+).

Modeled directly after Firefox 1.5 on Windows 2000 Professional:
- Classic toolbar stack: Menubar -> Navigation Bar -> Bookmarks Bar -> Tabs on Bottom
- Compact 23px Win2000 property-sheet tabs (2px top-corner chamfer, raised active tab merging into page)
- Real SE98 / Redmond97 colorful 22px/16px navigation icons (Back, Forward, Reload, Stop, Home, Downloads, New Tab)
- Compact 24px sunken white Address Bar with zero Proton breakout jump
- 2px sunken Win2000 web viewport frame + classic sunken putty #statuspanel
"""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_text

ICON_SEARCH_ROOTS = [
    Path.home() / ".local/share/icons",
    Path("/usr/share/icons"),
]


def _icon_data_uri(candidates: list[tuple[str, str, int, str]]) -> str | None:
    """Find a real classic PNG icon and encode it as a CSS data URI."""
    for theme, subdir, sz, stem in candidates:
        for root in ICON_SEARCH_ROOTS:
            p = root / theme / subdir / str(sz) / f"{stem}.png"
            if p.is_file():
                b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                return f'url("data:image/png;base64,{b64}")'
    return None


def _build_classic_icon_rules() -> str:
    """Emit CSS rules swapping Firefox's modern monochrome toolbar SVGs for real SE98/Redmond97 Win2000 PNGs."""
    icon_specs: list[tuple[str, int, list[tuple[str, str, int, str]]]] = [
        (
            "#back-button",
            24,
            [("SE98", "actions", 24, "go-previous"), ("SE98", "actions", 22, "go-previous"), ("Redmond97", "actions", 24, "go-previous")],
        ),
        (
            "#forward-button",
            24,
            [("SE98", "actions", 24, "go-next"), ("SE98", "actions", 22, "go-next"), ("Redmond97", "actions", 24, "go-next")],
        ),
        (
            "#reload-button",
            24,
            [("SE98", "actions", 24, "view-refresh"), ("SE98", "actions", 22, "view-refresh"), ("Redmond97", "actions", 24, "view-refresh")],
        ),
        (
            "#stop-button",
            24,
            [("SE98", "actions", 24, "process-stop"), ("SE98", "actions", 22, "process-stop"), ("Redmond97", "actions", 24, "process-stop")],
        ),
        (
            "#home-button",
            24,
            [("SE98", "actions", 24, "go-home"), ("SE98", "actions", 22, "go-home"), ("Redmond97", "actions", 24, "go-home")],
        ),
        (
            "#downloads-button",
            24,
            [("SE98", "actions", 24, "document-save"), ("SE98", "actions", 22, "document-save"), ("Redmond97", "actions", 24, "document-save")],
        ),
        (
            "#bookmarks-menu-button",
            22,
            [("SE98", "places", 22, "bookmarks"), ("SE98", "places", 16, "bookmarks")],
        ),
        (
            "#PanelUI-menu-button",
            22,
            [("SE98", "actions", 22, "application-menu"), ("SE98", "actions", 16, "application-menu")],
        ),
        (
            "#fxa-toolbar-menu-button",
            22,
            [("SE98", "actions", 22, "user-identity"), ("SE98", "actions", 16, "user-identity")],
        ),
        (
            "#tabs-newtab-button, #new-tab-button",
            16,
            [("SE98", "actions", 16, "tab-new"), ("Redmond97", "actions", 16, "tab-new")],
        ),
    ]

    blocks: list[str] = []
    for selector, px, cands in icon_specs:
        uri = _icon_data_uri(cands)
        if not uri:
            continue
        # Handle multi-selector entries cleanly
        sels = [s.strip() for s in selector.split(",")]
        icon_sels = ",\n".join(
            f"{s} > .toolbarbutton-icon,\n{s} > .toolbarbutton-badge-stack > .toolbarbutton-icon"
            for s in sels
        )
        blocks.append(
            f"""{icon_sels} {{
    list-style-image: {uri} !important;
    box-sizing: content-box !important;
    width: {px}px !important;
    height: {px}px !important;
    min-width: {px}px !important;
    min-height: {px}px !important;
    border: none !important;
    padding: 0px !important;
    image-rendering: pixelated !important;
    fill: none !important;
    -moz-context-properties: none !important;
}}"""
        )

    if not blocks:
        return ""

    return (
        "\n/* ==========================================================================\n"
        " * Real Windows 98/2000 Colorful Toolbar Icons (SE98 / Redmond97 PNGs)\n"
        " * Replaces flat modern monochrome SVGs; disabled Back/Forward grey out cleanly\n"
        " * ========================================================================== */\n"
        + "\n\n".join(blocks)
        + """

#back-button[disabled="true"] > .toolbarbutton-icon,
#forward-button[disabled="true"] > .toolbarbutton-icon,
toolbarbutton.toolbarbutton-1[disabled="true"] > .toolbarbutton-icon {
    filter: grayscale(100%) contrast(85%) brightness(105%) !important;
    opacity: 0.48 !important;
}
"""
    )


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

    classic_icons_css = _build_classic_icon_rules()

    css = f"""/* Plasma2000 Classic Firefox 1.5 / Windows 2000 userChrome.css
 * Authentic Win2000 browser organization for Firefox 130–162+:
 *   Row 1: Classic Menubar (File Edit View History Bookmarks Tools Help)
 *   Row 2: Navigation Toolbar (real colorful Win2000 icons + compact 24px sunken URL bar)
 *   Row 3: Bookmarks Toolbar (compact 22px etched band)
 *   Row 4: Tabs on Bottom (compact 23px Win2000 property-sheet tabs directly above webpage)
 *   Viewport: 2px sunken Win2000 inset frame + classic putty status bar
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
    --tab-min-height: 23px !important;
    --tab-border-radius: 2px !important;
    --tab-block-margin: 0px !important;
    --tab-inline-padding: 6px !important;
    --toolbarbutton-border-radius: 0px !important;
    --toolbarbutton-inner-padding: 3px !important;
    --toolbarbutton-outer-padding: 1px !important;
    --urlbar-min-height: 24px !important;
    --urlbar-container-height: 26px !important;
    --urlbar-icon-border-radius: 0px !important;
    --urlbar-box-bgcolor: {c["face"]} !important;
    --urlbar-box-hover-bgcolor: {c["faceHover"]} !important;
    --arrowpanel-border-radius: 0px !important;
    --panel-shadow: none !important;
    --tab-shadow: none !important;
    --urlbar-box-shadow: none !important;
    --focus-outline-color: {c["focus"]} !important;
}}

/* Uniform crisp Windows 2000 UI font + zero blurry shadows */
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
#sidebar-box *,
#statuspanel-label {{
    font-family: "Liberation Sans", "Noto Sans", sans-serif !important;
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

/* ==========================================================================
 * Classic Firefox 1.5 Toolbar Stack: Menubar -> Nav -> Bookmarks -> Tabs Bottom
 * ========================================================================== */
#navigator-toolbox {{
    display: flex !important;
    flex-direction: column !important;
    background-color: {c["face"]} !important;
    border: none !important;
    padding: 0px !important;
}}

/* Keep any Firefox notification/info bars cleanly below all toolbars and tabs */
#navigator-toolbox > :not(#toolbar-menubar):not(#nav-bar):not(#PersonalToolbar):not(#TabsToolbar) {{
    order: 10 !important;
}}

/* Row 1: Always-visible classic Win2000 Menubar (File Edit View History Bookmarks Tools Help) */
#toolbar-menubar {{
    order: 1 !important;
    visibility: visible !important;
    min-height: 21px !important;
    height: 21px !important;
    max-height: 22px !important;
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    padding: 0px 3px !important;
    margin: 0px !important;
}}

/* Hide duplicate CSD window buttons when native KWin titlebar is active */
#toolbar-menubar .titlebar-buttonbox-container,
#TabsToolbar .titlebar-buttonbox-container,
.titlebar-spacer {{
    display: none !important;
}}

#main-menubar {{
    align-items: center !important;
}}

#main-menubar > menu {{
    color: {c["text"]} !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    padding: 2px 6px !important;
    margin: 0px !important;
}}

#main-menubar > menu:is(:hover, [_moz-menuactive="true"], [open="true"]) {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

/* Row 2: Compact Classic Navigation Toolbar */
#nav-bar {{
    order: 2 !important;
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-top: 1px solid {c["bevelHighlight"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    padding: 2px 4px !important;
    min-height: 32px !important;
}}

#nav-bar-customization-target {{
    align-items: center !important;
}}

/* Collapse modern Proton wide flexible spacers so the Address Bar spans cleanly like Firefox 1.5 */
#nav-bar toolbarspring {{
    min-width: 2px !important;
    max-width: 6px !important;
}}

/* Row 3: Compact Bookmarks Toolbar */
#PersonalToolbar {{
    order: 3 !important;
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-top: 1px solid {c["bevelHighlight"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    padding: 1px 4px !important;
    min-height: 23px !important;
    font-size: 11.5px !important;
}}

#PersonalToolbar toolbarbutton.bookmark-item {{
    padding: 1px 5px !important;
    margin: 0px 1px !important;
    color: {c["text"]} !important;
    font-size: 11.5px !important;
    font-weight: 400 !important;
    border-radius: 0px !important;
}}

#PersonalToolbar toolbarbutton.bookmark-item:hover {{
    background-color: {c["face"]} !important;
    box-shadow: inset 1px 1px 0 {c["bevelHighlight"]}, inset -1px -1px 0 {c["bevelShadow"]} !important;
}}

#PersonalToolbar toolbarbutton.bookmark-item:active {{
    background-color: {c["facePressed"]} !important;
    box-shadow: inset 1px 1px 0 {c["bevelShadow"]}, inset -1px -1px 0 {c["bevelHighlight"]} !important;
}}

/* Row 4: Classic Firefox 1.5 Tabs on Bottom (recessed putty trough directly above page) */
#TabsToolbar {{
    order: 4 !important;
    background-color: #C4C0B8 !important;
    color: {c["text"]} !important;
    border: none !important;
    border-top: 1px solid {c["bevelShadow"]} !important;
    border-bottom: 1px solid {c["bevelHighlight"]} !important;
    box-shadow: inset 0 1px 0 {c["bevelDark"]} !important;
    padding: 3px 4px 0px 3px !important;
    min-height: 25px !important;
}}

#tabbrowser-tabs,
#tabbrowser-arrowscrollbox {{
    min-height: 23px !important;
}}

/* Remove Firefox's stray tab separators & Proton bloat */
.tabbrowser-tab::after,
.tabbrowser-tab::before {{
    display: none !important;
}}

/* ==========================================================================
 * Compact Authentic Firefox 1.5 / Win2000 Property-Sheet Tabs (23px tall)
 * ========================================================================== */
.tabbrowser-tab {{
    min-height: 23px !important;
    height: 23px !important;
    color: #202020 !important;
    padding-inline: 0px !important;
    margin: 0px 1px 0px 0px !important;
    font-size: 11.5px !important;
    font-weight: 400 !important;
}}

.tabbrowser-tab .tab-stack {{
    min-height: 23px !important;
}}

.tabbrowser-tab .tab-content {{
    padding: 0px 6px !important;
    gap: 5px !important;
}}

.tabbrowser-tab .tab-icon-image {{
    width: 15px !important;
    height: 15px !important;
}}

/* Inactive tab: sits 2px shorter & slightly darker putty behind active tab */
.tabbrowser-tab .tab-background {{
    background-color: #C4C0B8 !important;
    margin: 2px 0px 0px 0px !important;
    padding: 0px !important;
    border: none !important;
    outline: none !important;
    border-radius: 2px 2px 0px 0px !important;
    box-shadow:
        inset 1px 1px 0 {c["bevelLight"]},
        inset -1px 0px 0 {c["bevelDark"]},
        inset -2px 0px 0 {c["bevelShadow"]},
        inset 0px -1px 0 {c["bevelShadow"]} !important;
}}

.tabbrowser-tab:hover:not([selected]):not([selected="true"]) .tab-background {{
    background-color: {c["faceHover"]} !important;
}}

/* Active tab: pops up 2px taller, warm #D4D0C8 face, merges cleanly over bottom border */
.tabbrowser-tab:is([selected], [selected="true"]) {{
    color: {c["text"]} !important;
    position: relative !important;
    z-index: 4 !important;
}}

.tabbrowser-tab:is([selected], [selected="true"]) .tab-background {{
    background-color: {c["face"]} !important;
    margin: 0px 0px -1px 0px !important;
    padding: 0px !important;
    border: none !important;
    outline: none !important;
    border-radius: 2px 2px 0px 0px !important;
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

/* Compact classic tab close button (14x14 raised on hover, sunken on press) */
.tabbrowser-tab .tab-close-button {{
    width: 14px !important;
    height: 14px !important;
    padding: 2px !important;
    margin-inline-end: -2px !important;
    border-radius: 0px !important;
    color: #404040 !important;
}}

.tabbrowser-tab .tab-close-button:hover {{
    background-color: #B80000 !important;
    color: #FFFFFF !important;
    box-shadow: inset 1px 1px 0 #FF8080, inset -1px -1px 0 #600000 !important;
}}

.tabbrowser-tab .tab-close-button:active {{
    background-color: #900000 !important;
    color: #FFFFFF !important;
    box-shadow: inset 1px 1px 0 #400000, inset -1px -1px 0 #FF8080 !important;
}}

/* Compact New Tab & Tab strip buttons */
#TabsToolbar toolbarbutton {{
    padding: 1px 3px !important;
    margin: 0px 1px !important;
}}

/* ==========================================================================
 * Compact Win2000 Sunken White Address Bar (24px, Zero Proton Breakout Jump)
 * ========================================================================== */
#urlbar-container {{
    --urlbar-container-height: 26px !important;
    padding-block: 1px !important;
    margin-inline: 3px !important;
}}

#urlbar {{
    border: none !important;
    background: transparent !important;
    font-size: 12px !important;
    min-height: 24px !important;
    --urlbar-min-height: 24px !important;
}}

/* Prevent modern Proton zoom/pop-out jump when focusing or opening URL bar */
#urlbar[breakout] {{
    top: 0px !important;
    left: 0px !important;
    width: 100% !important;
    margin: 0px !important;
    padding: 0px !important;
}}

#urlbar[breakout][breakout-extend] {{
    top: 0px !important;
    left: 0px !important;
    width: 100% !important;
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
    height: 24px !important;
    min-height: 24px !important;
    padding: 1px 4px !important;
    border: none !important;
    border-radius: 0px !important;
    background: transparent !important;
}}

#urlbar-input {{
    font-size: 12px !important;
    color: {c["text"]} !important;
}}

#identity-box {{
    margin-inline-end: 4px !important;
    padding-inline: 3px !important;
    border-inline-end: 1px solid {c["bevelShadow"]} !important;
}}

#identity-icon-box,
#tracking-protection-icon-container {{
    padding-inline: 3px !important;
    background: transparent !important;
}}

/* Classic 1px black-bordered Win2000 URL autocomplete dropdown */
.urlbarView {{
    background-color: {c["viewBg"]} !important;
    border: 1px solid #000000 !important;
    margin-inline: 0px !important;
    margin-top: 1px !important;
}}

.urlbarView-row {{
    padding-block: 1px !important;
    font-size: 12px !important;
}}

.urlbarView-row:is([selected], [aria-selected="true"]) {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

.urlbarView-row:is([selected], [aria-selected="true"]) * {{
    color: {c["selectionText"]} !important;
}}

/* ==========================================================================
 * Classic Flat-Until-Hover 1px Win2000 Toolbar Buttons
 * ========================================================================== */
toolbarbutton.toolbarbutton-1 {{
    border: none !important;
    padding: 2px 3px !important;
    margin: 0px 1px !important;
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
{classic_icons_css}
/* ==========================================================================
 * 2px Sunken Win2000 Web Viewport Frame + Classic Permanent Bottom Status Bar
 * Matches Firefox 1.5 on Win98/2000: sunken "Done" well + 3-dot resize grip
 * ========================================================================== */
#browser {{
    background-color: {c["face"]} !important;
    padding: 2px 2px 22px 2px !important;
    position: relative !important;
}}

/* Permanent Win2000 20px bottom status bar well ("Done") + 3-diagonal-dot resize grip */
#browser::before {{
    content: "Done" !important;
    position: absolute !important;
    left: 2px !important;
    right: 20px !important;
    bottom: 2px !important;
    height: 18px !important;
    line-height: 18px !important;
    padding-left: 6px !important;
    font-family: "Liberation Sans", "Noto Sans", sans-serif !important;
    font-size: 11px !important;
    color: {c["text"]} !important;
    background-color: {c["face"]} !important;
    box-shadow:
        inset 1px 1px 0 {c["bevelShadow"]},
        inset -1px -1px 0 {c["bevelHighlight"]} !important;
    pointer-events: none !important;
    z-index: 1 !important;
}}

#browser::after {{
    content: "" !important;
    position: absolute !important;
    right: 2px !important;
    bottom: 2px !important;
    width: 16px !important;
    height: 18px !important;
    background-color: {c["face"]} !important;
    background-image:
        linear-gradient(135deg,
            transparent 0px, transparent 10px,
            {c["bevelHighlight"]} 10px, {c["bevelHighlight"]} 11px,
            {c["bevelShadow"]} 11px, {c["bevelShadow"]} 12px,
            transparent 12px, transparent 14px,
            {c["bevelHighlight"]} 14px, {c["bevelHighlight"]} 15px,
            {c["bevelShadow"]} 15px, {c["bevelShadow"]} 16px,
            transparent 16px, transparent 18px,
            {c["bevelHighlight"]} 18px, {c["bevelHighlight"]} 19px,
            {c["bevelShadow"]} 19px, {c["bevelShadow"]} 20px,
            transparent 20px) !important;
    box-shadow:
        inset 1px 1px 0 {c["bevelShadow"]},
        inset -1px -1px 0 {c["bevelHighlight"]} !important;
    pointer-events: none !important;
    z-index: 1 !important;
}}

#tabbrowser-tabbox {{
    border-top: 1px solid {c["bevelShadow"]} !important;
    border-left: 1px solid {c["bevelShadow"]} !important;
    border-right: 1px solid {c["bevelHighlight"]} !important;
    border-bottom: 1px solid {c["bevelHighlight"]} !important;
    box-shadow: inset 1px 1px 0 {c["bevelDark"]}, inset -1px -1px 0 {c["bevelLight"]} !important;
}}

/* Dock live hovered-URL #statuspanel directly over the permanent "Done" well */
#statuspanel {{
    position: fixed !important;
    bottom: 2px !important;
    left: 2px !important;
    max-width: calc(100vw - 24px) !important;
    margin: 0px !important;
    padding: 0px !important;
    z-index: 5 !important;
}}

#statuspanel-label {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    font-size: 11px !important;
    height: 18px !important;
    line-height: 16px !important;
    border: none !important;
    border-radius: 0px !important;
    padding: 1px 6px !important;
    margin: 0px !important;
    box-shadow:
        inset 1px 1px 0 {c["bevelShadow"]},
        inset -1px -1px 0 {c["bevelHighlight"]} !important;
}}

/* ==========================================================================
 * Menus, Submenus, Context Menus & Hamburger AppMenu Panel
 * ========================================================================== */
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
    font-size: 12px !important;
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
    font-size: 12px !important;
    font-weight: 700 !important;
    padding: 4px 6px !important;
}}

/* Classic Win2000 Findbar */
findbar {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-top: 1px solid {c["bevelShadow"]} !important;
    box-shadow: inset 0 1px 0 {c["bevelHighlight"]} !important;
    padding: 3px 6px !important;
}}

.findbar-textbox {{
    background-color: {c["viewBg"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    font-size: 12px !important;
    box-shadow: {field_in} !important;
}}

findbar toolbarbutton {{
    box-shadow: {bevel_out} !important;
    padding: 2px 6px !important;
}}

findbar toolbarbutton:active {{
    box-shadow: {bevel_in} !important;
}}
"""
    write_text(ff_dir / "userChrome.css", css)

    readme = """Plasma2000 Firefox 1.5 / Windows 2000 Theme Pack
=================================================

Run `./install.sh --firefox` to install userChrome.css and automatically enable:
  - toolkit.legacyUserProfileCustomizations.stylesheets = true
  - browser.tabs.inTitlebar = 0 (native KWin Aurorae Windows 2000 titlebar)
  - browser.uidensity = 1 (compact classic toolbar & tab metrics)

Layout matches Firefox 1.5 on Windows 2000:
  Menubar -> Navigation Bar (colorful SE98/Redmond97 icons + 24px sunken URL bar)
  -> Bookmarks Bar -> Compact 23px Tabs on Bottom -> 2px Sunken Viewport.

Restart Firefox to apply.
"""
    write_text(ff_dir / "README.txt", readme)
    return ff_dir
