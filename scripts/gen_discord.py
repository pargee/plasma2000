"""Generate Windows 2000 Discord / Vesktop / Vencord / BetterDiscord .theme.css packs for Plasma2000."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_text


def _shared_typography_css(c: dict[str, str], *, is_dark: bool) -> str:
    """Unified Windows 2000 typography, 13/12/11px scale & calm regular-weight chrome."""
    ts_color = "#8E9DB5" if is_dark else c["textMuted"]
    cat_color = "#9BA9C2" if is_dark else c["textMuted"]
    link_color = "#A6CAF0" if is_dark else c["link"]
    visited_color = "#C9A8F0" if is_dark else c["visited"]
    hover_bevel = (
        "inset 1px 1px 0 #3A475E, inset -1px -1px 0 #05080F"
        if is_dark
        else f"inset 1px 1px 0 {c['bevelHighlight']}, inset -1px -1px 0 {c['bevelShadow']}"
    )
    active_bevel = (
        "inset 1px 1px 0 #05080F, inset -1px -1px 0 #3A475E"
        if is_dark
        else f"inset 1px 1px 0 {c['bevelShadow']}, inset -1px -1px 0 {c['bevelHighlight']}"
    )

    return f"""
/* ==========================================================================
 * Unified Windows 2000 Typography, Weight Restraint & Chrome Density
 * Scale: 13px chat content | 12px primary UI labels | 11px buttons/headers/meta
 * Weight: calm regular (400) across all chrome; bold reserved for chat usernames & headings
 * ========================================================================== */
body,
#app-mount,
#app-mount button,
#app-mount input,
#app-mount textarea {{
    font-family: "Liberation Sans", "Noto Sans", sans-serif !important;
    -webkit-font-smoothing: subpixel-antialiased !important;
    text-rendering: optimizeLegibility !important;
    text-shadow: none !important;
}}

/* Trim modern oversized top bars to authentic Win2000 toolbar proportions */
.visual-refresh {{
    --custom-app-top-bar-height: 26px !important;
}}

.visual-refresh [class*="bar_"][class*="base_"],
.visual-refresh div[class^="bar_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
}}

section[class*="title_"],
header[class*="header_"] {{
    min-height: 32px !important;
    height: auto !important;
    font-size: 12px !important;
    font-weight: 400 !important;
}}

/* Server title & Channel header -> calm regular 12px Win2000 toolbar label (bold stays on native titlebar) */
header[class*="header_"] h1,
header[class*="header_"] h2,
section[class*="title_"] h1,
section[class*="title_"] h2,
[class*="titleWrapper_"] h1,
[class*="titleWrapper_"] h2 {{
    font-size: 12px !important;
    font-weight: 400 !important;
    line-height: 1.25 !important;
}}

/* Channel topic subtitle */
[class*="topic_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
    line-height: 1.25 !important;
}}

/* Sidebar navigation, channels, DMs & member list -> calm 12px regular Win2000 Explorer tree */
[class*="sidebar_"] [class*="name_"],
[class*="privateChannels_"] [class*="name_"],
[class*="members_"] [class*="name_"],
[class*="members_"] [class*="username_"] {{
    font-size: 12px !important;
    line-height: 1.28 !important;
    font-weight: 400 !important;
}}

/* Category & section headers -> calm 11px regular muted metadata (no bold chrome headers) */
[class*="sidebar_"] h2,
[class*="privateChannelsHeaderContainer_"],
[class*="membersGroup_"],
[class*="peopleColumn_"] h2 {{
    font-size: 11px !important;
    font-weight: 400 !important;
    letter-spacing: 0.03em !important;
    text-transform: uppercase !important;
    color: {cat_color} !important;
}}

/* Bottom-left user dock & voice status -> 12px primary / 11px secondary, regular weight */
[class*="panels_"] [class*="title_"],
[class*="panels_"] [class*="panelTitleContainer_"] {{
    font-size: 12px !important;
    font-weight: 400 !important;
    line-height: 1.2 !important;
}}

[class*="panels_"] [class*="subtext_"],
[class*="panels_"] [class*="channel_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
    line-height: 1.2 !important;
}}

/* Chat message body -> crisp 13px regular */
[class*="message_"] [class*="markup_"],
[class*="messageContent_"] {{
    font-size: 13px !important;
    line-height: 1.38 !important;
    font-weight: 400 !important;
}}

/* Preserve bold for user-authored Markdown headings & strong tags inside messages */
[class*="markup_"] h1,
[class*="markup_"] h2,
[class*="markup_"] h3,
[class*="markup_"] strong {{
    font-weight: 700 !important;
}}

/* Chat usernames -> bold 13px so speakers clearly stand out in chat */
[class*="message_"] [class*="username_"],
[class*="headerText_"] [class*="username_"] {{
    font-size: 13px !important;
    font-weight: 700 !important;
    line-height: 1.38 !important;
    letter-spacing: 0.01em !important;
    margin-right: 4px !important;
}}

/* Timestamps -> crisp 11px monospace/tabular metadata */
[class*="message_"] [class*="timestamp_"],
[class*="message_"] time {{
    font-family: "Liberation Mono", "DejaVu Sans Mono", monospace !important;
    font-size: 11px !important;
    font-weight: 400 !important;
    line-height: 1.38 !important;
    color: {ts_color} !important;
    font-variant-numeric: tabular-nums !important;
}}

/* Date divider labels -> calm 11px regular */
[class*="divider_"] [class*="content_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
    letter-spacing: 0.01em !important;
}}

/* Links -> classic Win2000 underlined-on-hover styling */
[class*="markup_"] a,
[class*="embed_"] a {{
    color: {link_color} !important;
    text-decoration: none !important;
}}

[class*="markup_"] a:hover,
[class*="embed_"] a:hover {{
    text-decoration: underline !important;
}}

[class*="markup_"] a:visited {{
    color: {visited_color} !important;
}}

/* Code blocks & inline code -> crisp 12px Liberation Mono */
[class*="markup_"] code,
[class*="markup_"] pre {{
    font-family: "Liberation Mono", "DejaVu Sans Mono", monospace !important;
    font-size: 12px !important;
    line-height: 1.35 !important;
}}

/* Embeds typography hierarchy */
[class*="embedProvider_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
}}

[class*="embedAuthorName_"] {{
    font-size: 12px !important;
    font-weight: 400 !important;
}}

[class*="embedTitle_"] {{
    font-size: 13px !important;
    font-weight: 700 !important;
    line-height: 1.3 !important;
}}

[class*="embedDescription_"],
[class*="embedFieldValue_"] {{
    font-size: 12px !important;
    font-weight: 400 !important;
    line-height: 1.35 !important;
}}

/* Message composer -> clean 12.5px regular text box */
[class*="channelTextArea_"] [class*="slateTextArea_"],
[class*="channelTextArea_"] [class*="placeholder_"],
[class*="channelTextArea_"] [class*="textArea_"] {{
    font-size: 12.5px !important;
    font-weight: 400 !important;
    line-height: 1.35 !important;
}}

/* Buttons, tabs, search bars, menus & tooltips -> unified 11px regular Win2000 chrome */
[class*="searchBar_"],
[class*="searchBar_"] input,
[class*="searchBar_"] button,
[class*="tabBar_"] [class*="item_"],
[class*="menu_"] [role="menuitem"],
[class*="tooltip_"],
[role="tooltip"],
button[class*="lookFilled_"],
button[class*="lookOutlined_"],
button[class*="button_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
    line-height: 1.25 !important;
}}

[class*="reactionCount_"] {{
    font-size: 11px !important;
    font-weight: 400 !important;
}}

/* Win2000 flat-until-hover toolbar buttons (top header, bar icons, composer icons) */
section[class*="title_"] [class*="iconWrapper_"],
.visual-refresh [class*="bar_"] [class*="iconWrapper_"],
[class*="channelTextArea_"] button {{
    padding: 3px !important;
}}

section[class*="title_"] [class*="iconWrapper_"]:hover,
.visual-refresh [class*="bar_"] [class*="iconWrapper_"]:hover,
[class*="channelTextArea_"] button:hover {{
    box-shadow: {hover_bevel} !important;
}}

section[class*="title_"] [class*="iconWrapper_"]:active,
.visual-refresh [class*="bar_"] [class*="iconWrapper_"]:active,
[class*="channelTextArea_"] button:active {{
    box-shadow: {active_bevel} !important;
}}
"""


def _classic_theme_css(c: dict[str, str], version: str) -> str:
    bevel_out = (
        f"inset 1px 1px 0 {c['bevelHighlight']}, "
        f"inset -1px -1px 0 {c['bevelDark']}, "
        f"inset 2px 2px 0 {c['bevelLight']}, "
        f"inset -2px -2px 0 {c['bevelShadow']}"
    )
    bevel_out_thin = (
        f"inset 1px 1px 0 {c['bevelHighlight']}, "
        f"inset -1px -1px 0 {c['bevelShadow']}"
    )
    bevel_in = (
        f"inset 1px 1px 0 {c['bevelShadow']}, "
        f"inset -1px -1px 0 {c['bevelHighlight']}, "
        f"inset 2px 2px 0 {c['bevelDark']}, "
        f"inset -2px -2px 0 {c['bevelLight']}"
    )
    bevel_in_thin = (
        f"inset 1px 1px 0 {c['bevelShadow']}, "
        f"inset -1px -1px 0 {c['bevelHighlight']}"
    )
    dither_svg = (
        "url(\"data:image/svg+xml,"
        "%3Csvg xmlns='http://www.w3.org/2000/svg' width='2' height='2'%3E"
        "%3Crect width='1' height='1' fill='%23FFFFFF'/%3E"
        "%3Crect x='1' y='1' width='1' height='1' fill='%23FFFFFF'/%3E"
        "%3Crect x='1' width='1' height='1' fill='%23D4D0C8'/%3E"
        "%3Crect y='1' width='1' height='1' fill='%23D4D0C8'/%3E"
        "%3C/svg%3E\")"
    )

    return f"""/**
 * @name Plasma2000 Classic
 * @description Authentic Windows 2000 Professional chrome (#D4D0C8 putty, 0px corners, 2px 3D bevels, sunken white chat/lists, crisp Win2000 typography & bold navy usernames) for Vesktop, Vencord, and BetterDiscord.
 * @author Plasma2000 Contributors
 * @version {version}
 * @source https://github.com/pargee/plasma2000
 */

:root,
.theme-light,
.theme-dark,
.theme-darker,
.theme-midnight,
.visual-refresh {{
    /* Typography */
    --font-primary: "Liberation Sans", "Noto Sans", sans-serif !important;
    --font-display: "Liberation Sans", "Noto Sans", sans-serif !important;
    --font-headline: "Liberation Sans", "Noto Sans", sans-serif !important;
    --font-code: "Liberation Mono", "DejaVu Sans Mono", monospace !important;

    /* 0px Classic Win2000 Corners */
    --radius-none: 0px !important;
    --radius-xs: 0px !important;
    --radius-sm: 0px !important;
    --radius-md: 0px !important;
    --radius-lg: 0px !important;
    --radius-xl: 0px !important;
    --radius-xxl: 0px !important;
    --radius-round: 0px !important;

    /* Visual Refresh Semantic Surfaces */
    --bg-base-primary: {c["face"]} !important;
    --bg-base-secondary: {c["face"]} !important;
    --bg-base-tertiary: {c["faceAlt"]} !important;
    --bg-overlay-app-frame: {c["face"]} !important;
    --bg-surface-overlay: {c["face"]} !important;
    --bg-surface-raised: {c["face"]} !important;
    --bg-brand: {c["selectionBg"]} !important;

    --background-base-low: {c["face"]} !important;
    --background-base-lower: {c["face"]} !important;
    --background-base-lowest: #C8C4BC !important;
    --background-surface-high: {c["face"]} !important;
    --background-surface-higher: {c["faceAlt"]} !important;
    --background-surface-highest: {c["faceHover"]} !important;
    --background-brand: {c["selectionBg"]} !important;

    --chat-background-default: {c["viewBg"]} !important;
    --channeltextarea-background: {c["viewBg"]} !important;
    --input-background: {c["viewBg"]} !important;
    --input-background-default: {c["viewBg"]} !important;
    --input-border-default: {c["bevelDark"]} !important;
    --input-border-hover: {c["bevelDark"]} !important;
    --input-border-active: {c["focus"]} !important;
    --input-text-default: {c["text"]} !important;
    --input-placeholder-text-default: {c["textMuted"]} !important;
    --textbox-markdown-syntax: {c["textMuted"]} !important;

    /* Classic Discord Surface Tokens */
    --background-primary: {c["viewBg"]} !important;
    --background-secondary: {c["face"]} !important;
    --background-secondary-alt: {c["faceAlt"]} !important;
    --background-tertiary: #C8C4BC !important;
    --background-floating: {c["face"]} !important;
    --background-accent: {c["selectionBg"]} !important;
    --background-nested-floating: {c["viewAlt"]} !important;
    --background-mentioned: #FFF8D6 !important;
    --background-mentioned-hover: #FFF0B3 !important;
    --background-message-hover: {c["hoverBg"]} !important;
    --background-message-highlight: #E5EFFA !important;
    --background-message-highlight-hover: #D4E5F7 !important;
    --background-modifier-hover: {c["hoverBg"]} !important;
    --background-modifier-active: {c["facePressed"]} !important;
    --background-modifier-selected: {c["selectionBg"]} !important;
    --background-modifier-accent: {c["bevelShadow"]} !important;
    --home-background: {c["face"]} !important;
    --modal-background: {c["face"]} !important;
    --modal-footer-background: {c["face"]} !important;
    --card-primary-bg: {c["viewBg"]} !important;
    --card-secondary-bg: {c["faceAlt"]} !important;
    --bg-mod-faint: {c["faceAlt"]} !important;
    --bg-mod-subtle: {c["hoverBg"]} !important;
    --bg-mod-normal: {c["facePressed"]} !important;
    --bg-mod-strong: #B6B2AA !important;

    /* Visual Refresh + Classic Text Tokens (Exact #000000 primary / #595750 muted) */
    --text-primary: {c["text"]} !important;
    --text-default: {c["text"]} !important;
    --text-normal: {c["text"]} !important;
    --text-strong: {c["text"]} !important;
    --text-secondary: {c["textMuted"]} !important;
    --text-tertiary: {c["textMuted"]} !important;
    --text-subtle: {c["textMuted"]} !important;
    --text-muted: {c["textMuted"]} !important;
    --text-link: {c["link"]} !important;
    --text-link-low-saturation: {c["selectionAlt"]} !important;
    --text-positive: {c["positive"]} !important;
    --text-warning: {c["neutral"]} !important;
    --text-danger: {c["negative"]} !important;
    --text-feedback-positive: {c["positive"]} !important;
    --text-feedback-warning: {c["neutral"]} !important;
    --text-feedback-critical: {c["negative"]} !important;
    --text-brand: {c["selectionBg"]} !important;
    --header-primary: {c["text"]} !important;
    --header-secondary: {c["textMuted"]} !important;
    --channels-default: {c["text"]} !important;
    --channel-icon: {c["text"]} !important;

    /* Visual Refresh + Classic Interactive & Icon Tokens */
    --interactive-normal: {c["text"]} !important;
    --interactive-hover: {c["text"]} !important;
    --interactive-active: {c["text"]} !important;
    --interactive-muted: {c["textMuted"]} !important;
    --interactive-text-default: {c["text"]} !important;
    --interactive-text-hover: {c["text"]} !important;
    --interactive-text-active: {c["text"]} !important;
    --interactive-text-muted: {c["textMuted"]} !important;
    --interactive-icon-default: {c["text"]} !important;
    --interactive-icon-hover: {c["text"]} !important;
    --interactive-icon-active: {c["text"]} !important;
    --interactive-icon-muted: {c["textMuted"]} !important;
    --icon-default: {c["text"]} !important;
    --icon-strong: {c["text"]} !important;
    --icon-subtle: {c["textMuted"]} !important;
    --icon-muted: {c["textMuted"]} !important;
    --icon-primary: {c["text"]} !important;
    --icon-secondary: {c["textMuted"]} !important;
    --icon-tertiary: {c["textMuted"]} !important;

    /* Win2000 Navy Brand & Visual Refresh Control Tokens */
    --brand-360: {c["selectionAlt"]} !important;
    --brand-400: {c["selectionAlt"]} !important;
    --brand-430: {c["selectionAlt"]} !important;
    --brand-500: {c["selectionBg"]} !important;
    --brand-530: {c["selectionBg"]} !important;
    --brand-560: {c["selectionAlt"]} !important;
    --brand-600: #061A4D !important;
    --control-brand-foreground: {c["selectionBg"]} !important;
    --control-brand-foreground-new: {c["selectionBg"]} !important;
    --control-primary-background-default: {c["selectionBg"]} !important;
    --control-primary-background-hover: {c["selectionAlt"]} !important;
    --control-primary-background-active: #061A4D !important;
    --control-primary-text-default: {c["selectionText"]} !important;
    --control-primary-border-default: {c["bevelDark"]} !important;
    --control-secondary-background-default: {c["face"]} !important;
    --control-secondary-background-hover: {c["faceHover"]} !important;
    --control-secondary-background-active: {c["facePressed"]} !important;
    --control-secondary-text-default: {c["text"]} !important;
    --control-secondary-border-default: {c["bevelDark"]} !important;
    --control-subtle-background-default: transparent !important;
    --control-subtle-background-hover: {c["faceHover"]} !important;
    --control-subtle-background-active: {c["facePressed"]} !important;
    --mention-background: #DCE7F5 !important;
    --mention-foreground: {c["selectionBg"]} !important;
    --focus-primary: {c["focus"]} !important;

    /* Borders & Dividers */
    --border-subtle: {c["bevelShadow"]} !important;
    --border-normal: {c["bevelShadow"]} !important;
    --border-strong: {c["bevelDark"]} !important;
    --border-faint: {c["bevelLight"]} !important;
    --background-code: {c["viewAlt"]} !important;

    /* Classic Buttons */
    --button-secondary-background: {c["face"]} !important;
    --button-secondary-background-hover: {c["faceHover"]} !important;
    --button-secondary-background-active: {c["facePressed"]} !important;
    --button-filled-brand-background: {c["selectionBg"]} !important;
    --button-filled-brand-background-hover: {c["selectionAlt"]} !important;
    --button-filled-brand-text: {c["selectionText"]} !important;

    /* Scrollbars */
    --scrollbar-thin-thumb: {c["face"]} !important;
    --scrollbar-thin-track: {c["faceAlt"]} !important;
    --scrollbar-auto-thumb: {c["face"]} !important;
    --scrollbar-auto-track: {c["faceAlt"]} !important;

    /* Remove modern soft shadows */
    --elevation-stroke: 0 0 0 1px {c["bevelDark"]} !important;
    --elevation-low: none !important;
    --elevation-medium: {bevel_out} !important;
    --elevation-high: {bevel_out} !important;
    --legacy-elevation-low: none !important;
    --legacy-elevation-high: {bevel_out} !important;
}}

/* Universal 0px Win2000 sharpness — eliminates ALL stray rounded pills, date chips,
 * reaction pills, badges, menus, cards, and inputs while leaving SVG shapes intact */
#app-mount *:not(svg):not(svg *),
#app-mount *::before,
#app-mount *::after {{
    border-radius: 0px !important;
}}

/* Keep tiny status dots circular where Discord uses CSS-drawn dots */
[class*="status_"][class*="dot_"],
[class*="dots_"] * {{
    border-radius: 50% !important;
}}

{_shared_typography_css(c, is_dark=False)}

/* Visual Refresh top toolbar strip -> crisp Win2000 chrome bar */
.visual-refresh [class*="bar_"][class*="base_"],
.visual-refresh div[class^="bar_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    box-shadow: inset 0 -1px 0 {c["bevelHighlight"]} !important;
}}

/* Server list rail (leftmost) */
nav[aria-label="Servers sidebar"],
[class*="guilds_"] {{
    background-color: {c["face"]} !important;
    border-right: 1px solid {c["bevelShadow"]} !important;
    box-shadow: inset -1px 0 0 {c["bevelHighlight"]} !important;
}}

/* Discord Home button in server rail -> Win2000 Navy raised bevel instead of blurple */
[class*="childWrapper_"],
[class*="wrapper_"][data-list-item-id="guildsnav___home"] [class*="childWrapper_"] {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
    box-shadow: {bevel_out} !important;
}}

[class*="circleIconButton_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    box-shadow: {bevel_out} !important;
}}

[class*="circleIconButton_"]:hover {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

/* Unread notification badges & "NEW" server rail bars -> crisp Win2000 squared badges */
[class*="numberBadge_"] {{
    background-color: {c["negative"]} !important;
    color: #FFFFFF !important;
    border: 1px solid {c["bevelDark"]} !important;
}}

[class*="unreadMentionsBar_"],
[class*="unreadMentionsIndicator"] [class*="bar_"] {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
    border: none !important;
    box-shadow: {bevel_out_thin} !important;
}}

/* Channel / DM sidebar */
[class*="sidebar_"],
[class*="sidebarList_"],
[class*="privateChannels_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-right: 1px solid {c["bevelShadow"]} !important;
}}

[class*="privateChannels_"] [class*="name_"],
[class*="privateChannels_"] [class*="title_"],
[class*="sidebar_"] [class*="channel_"] [class*="name_"] {{
    color: {c["text"]} !important;
}}

[class*="privateChannels_"] [class*="subText_"] {{
    color: {c["textMuted"]} !important;
    font-size: 11px !important;
}}

/* Top-left "Find or start a conversation" button -> single clean sunken white Win2000 field */
[class*="privateChannels_"] [class*="searchBar_"] {{
    background-color: {c["face"]} !important;
    box-shadow: none !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    padding: 6px 8px !important;
}}

[class*="privateChannels_"] [class*="searchBar_"] button,
[class*="searchBarComponent_"] {{
    background-color: {c["viewBg"]} !important;
    color: #3A3934 !important;
    box-shadow: {bevel_in} !important;
    border: none !important;
    padding: 4px 8px !important;
    text-align: left !important;
}}

[class*="privateChannels_"] [class*="searchBar_"] button *,
[class*="searchBarComponent_"] * {{
    color: #3A3934 !important;
}}

/* Unified sunken white Search bars (Friends search & top-right Channel search) */
[class*="peopleColumn_"] [class*="searchBar_"],
[class*="search_"] [class*="searchBar_"],
[class*="searchBar_"]:has(input) {{
    background-color: {c["viewBg"]} !important;
    color: {c["text"]} !important;
    box-shadow: {bevel_in} !important;
    border: none !important;
}}

[class*="searchBar_"] input,
[class*="searchBar_"] [class*="inner_"],
[class*="searchBar_"] [class*="iconLayout_"],
[class*="search_"] [class*="DraftEditor"],
[class*="search_"] [class*="public-DraftEditor"] {{
    background-color: transparent !important;
    box-shadow: none !important;
    border: none !important;
    color: {c["text"]} !important;
}}

[class*="searchBar_"] input::placeholder,
[class*="search_"] [class*="public-DraftEditorPlaceholder"] {{
    color: #595750 !important;
    opacity: 1 !important;
}}

/* Bottom-left User & Voice Panel Dock — preserve Discord's native positioning/width */
[class*="panels_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    border-top: 1px solid {c["bevelShadow"]} !important;
    box-shadow: {bevel_out} !important;
}}

[class*="panels_"] [class*="wrapper_"],
[class*="panels_"] [class*="container_"],
[class*="panels_"] [class*="connection_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
}}

[class*="rtcConnectionStatusConnected_"],
[class*="ping_"] {{
    color: {c["positive"]} !important;
}}

[class*="actionButtons_"] button {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: {bevel_out} !important;
}}

[class*="actionButtons_"] button:hover {{
    background-color: {c["faceHover"]} !important;
}}

[class*="actionButtons_"] button:active {{
    background-color: {c["facePressed"]} !important;
    box-shadow: {bevel_in_thin} !important;
}}

[class*="panels_"] [class*="buttons_"] {{
    gap: 2px !important;
}}

[class*="panels_"] [class*="buttons_"] [class*="micButtonParent_"],
[class*="panels_"] [class*="buttons_"] [class*="button_"] {{
    background-color: transparent !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: none !important;
}}

[class*="panels_"] [class*="buttons_"] button:hover {{
    background-color: {c["faceHover"]} !important;
    box-shadow: {bevel_out_thin} !important;
}}

[class*="panels_"] [class*="buttons_"] button:active {{
    background-color: {c["facePressed"]} !important;
    box-shadow: {bevel_in_thin} !important;
}}

[class*="panels_"] [class*="buttons_"] [class*="redGlow_"],
[class*="panels_"] [class*="buttons_"] [aria-checked="true"][aria-label*="Mute"],
[class*="panels_"] [class*="buttons_"] [aria-checked="true"][aria-label*="Deafen"] {{
    background-color: #E8D5D5 !important;
    box-shadow: {bevel_in_thin} !important;
}}

[class*="panels_"] [class*="buttons_"] [class*="redGlow_"] svg,
[class*="panels_"] [class*="buttons_"] [aria-checked="true"][aria-label*="Mute"] svg,
[class*="panels_"] [class*="buttons_"] [aria-checked="true"][aria-label*="Deafen"] svg {{
    color: {c["negative"]} !important;
}}

/* Selected channel / DM / Friends nav item -> Win2000 Navy with crisp white text & icons */
[class*="modeSelected_"] [class*="link_"],
[class*="channel_"] [aria-selected="true"],
[class*="selected_"][class*="interactive_"],
[class*="privateChannels_"] [class*="selected_"] {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

[class*="modeSelected_"] [class*="link_"] *,
[class*="channel_"] [aria-selected="true"] *,
[class*="selected_"][class*="interactive_"] *,
[class*="privateChannels_"] [class*="selected_"] * {{
    color: {c["selectionText"]} !important;
    fill: {c["selectionText"]} !important;
}}

[class*="link_"]:hover,
[class*="interactive_"]:hover {{
    background-color: {c["hoverBg"]} !important;
    color: {c["text"]} !important;
}}

/* Top channel & Friends header bar -> raised Win2000 chrome bar */
section[class*="title_"],
header[class*="header_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
    box-shadow: inset 0 -1px 0 {c["bevelHighlight"]} !important;
}}

/* Friends header tabs */
[class*="tabBar_"] [class*="item_"] {{
    color: {c["text"]} !important;
    background-color: transparent !important;
    padding: 3px 10px !important;
}}

[class*="tabBar_"] [class*="item_"]:hover {{
    background-color: {c["faceHover"]} !important;
    box-shadow: {bevel_out_thin} !important;
}}

[class*="tabBar_"] [class*="item_"][aria-selected="true"],
[class*="tabBar_"] [class*="item_"][class*="selected_"] {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
    box-shadow: {bevel_in_thin} !important;
}}

/* "Add Friend" button -> calm Win2000 raised putty pushbutton with plain #000000 text */
[class*="tabBar_"] [class*="addFriend_"],
[class*="addFriend_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    box-shadow: {bevel_out} !important;
}}

[class*="tabBar_"] [class*="addFriend_"]:hover,
[class*="addFriend_"]:hover {{
    background-color: {c["faceHover"]} !important;
    color: {c["text"]} !important;
}}

[class*="tabBar_"] [class*="addFriend_"]:active,
[class*="addFriend_"]:active {{
    background-color: {c["facePressed"]} !important;
    box-shadow: {bevel_in_thin} !important;
}}

[class*="tabBar_"] [class*="addFriend_"] *,
[class*="addFriend_"] * {{
    color: {c["text"]} !important;
}}

/* Main Chat Viewport & Friends List -> crisp 2px sunken Win2000 white pane */
main[class*="chatContent_"],
[class*="messagesWrapper_"],
[class*="peopleColumn_"] {{
    background-color: {c["viewBg"]} !important;
    color: {c["text"]} !important;
    box-shadow: {bevel_in} !important;
}}

/* Default (uncolored) chat usernames -> Win2000 Navy #0A246A */
[class*="message_"] [class*="username_"]:not([style*="color"]),
[class*="headerText_"] [class*="username_"]:not([style*="color"]) {{
    color: {c["selectionBg"]} !important;
}}

/* Date Dividers -> crisp Win2000 horizontal rule + squared grooved tag */
[class*="divider_"][class*="hasContent_"] {{
    border-top: 1px solid {c["bevelShadow"]} !important;
    box-shadow: 0 1px 0 {c["bevelLight"]} !important;
}}

[class*="divider_"] [class*="content_"] {{
    background-color: {c["faceAlt"]} !important;
    color: {c["text"]} !important;
    border: 1px solid {c["bevelShadow"]} !important;
    box-shadow: {bevel_out_thin} !important;
    padding: 1px 8px !important;
}}

/* New / Unread divider */
[class*="divider_"][class*="isUnread_"] {{
    border-top: 1px solid {c["negative"]} !important;
}}

[class*="unreadPill_"] {{
    background-color: {c["negative"]} !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}

[class*="unreadPillCap_"] {{
    display: none !important;
}}

/* Message Reactions -> crisp mini raised Win2000 putty buttons */
[class*="reaction_"],
[class*="reactionBtn_"] {{
    background-color: {c["face"]} !important;
    border: none !important;
    box-shadow: {bevel_out_thin} !important;
    color: {c["text"]} !important;
}}

[class*="reaction_"]:hover,
[class*="reactionBtn_"]:hover {{
    background-color: {c["faceHover"]} !important;
}}

[class*="reaction_"][class*="reactionMe_"] {{
    background-color: {c["hoverBg"]} !important;
    box-shadow: {bevel_in_thin} !important;
    outline: 1px solid {c["selectionBg"]} !important;
}}

[class*="reactionCount_"] {{
    color: {c["text"]} !important;
}}

/* Friends list rows & action buttons */
[class*="peopleListItem_"] {{
    border-top: 1px solid #E4E1DA !important;
}}

[class*="peopleListItem_"]:hover {{
    background-color: {c["hoverBg"]} !important;
    border-color: {c["hoverBorder"]} !important;
}}

[class*="actionButton_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    box-shadow: {bevel_out_thin} !important;
}}

[class*="actionButton_"]:hover {{
    background-color: {c["faceHover"]} !important;
}}

/* Active Now right sidebar */
[class*="nowPlayingColumn_"],
[class*="nowPlayingColumn_"] [class*="container_"],
[class*="nowPlayingColumn_"] [class*="scroller_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
}}

[class*="nowPlayingColumn_"] [class*="emptyCard_"] {{
    background-color: {c["viewAlt"]} !important;
    color: {c["text"]} !important;
    box-shadow: {bevel_in_thin} !important;
}}

/* Message Composer Input -> sunken Win2000 text well */
[class*="form_"] {{
    background-color: {c["face"]} !important;
    padding-top: 6px !important;
    border-top: 1px solid {c["bevelHighlight"]} !important;
}}

[class*="channelTextArea_"] [class*="scrollableContainer_"],
[class*="channelTextArea_"] {{
    background-color: {c["viewBg"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: {bevel_in} !important;
}}

/* Standalone text inputs & textareas */
input[type="text"],
input[type="search"],
input[type="password"],
textarea {{
    background-color: {c["viewBg"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: {bevel_in} !important;
}}

/* Member List right pane */
aside[class*="membersWrap_"],
[class*="members_"] {{
    background-color: {c["face"]} !important;
    border-left: 1px solid {c["bevelShadow"]} !important;
}}

/* Code blocks & inline code */
[class*="markup_"] pre,
[class*="markup_"] code {{
    background-color: {c["viewAlt"]} !important;
    color: {c["text"]} !important;
    border: 1px solid {c["bevelShadow"]} !important;
}}

/* Embeds */
[class*="embedFull_"] {{
    background-color: {c["viewAlt"]} !important;
    border-top: 1px solid {c["bevelShadow"]} !important;
    border-right: 1px solid {c["bevelShadow"]} !important;
    border-bottom: 1px solid {c["bevelShadow"]} !important;
}}

/* Buttons -> classic raised 3D Win2000 pushbuttons */
button[class*="lookFilled_"],
button[class*="lookOutlined_"],
button[class*="button_"][class*="filled_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: {bevel_out} !important;
}}

button[class*="lookFilled_"]:hover,
button[class*="lookOutlined_"]:hover,
button[class*="button_"][class*="filled_"]:hover {{
    background-color: {c["faceHover"]} !important;
}}

button[class*="lookFilled_"]:active,
button[class*="lookOutlined_"]:active,
button[class*="button_"][class*="filled_"]:active {{
    background-color: {c["facePressed"]} !important;
    box-shadow: {bevel_in_thin} !important;
}}

/* Context Menus, Popouts & Modals -> Win2000 raised window frame */
[class*="menu_"],
[role="menu"],
[role="dialog"],
[class*="popout_"],
[class*="userPopoutOuter_"] {{
    background-color: {c["face"]} !important;
    color: {c["text"]} !important;
    border: none !important;
    box-shadow: {bevel_out} !important;
}}

[class*="menu_"] [class*="focused_"],
[role="menuitem"]:hover,
[role="menuitem"][aria-selected="true"] {{
    background-color: {c["selectionBg"]} !important;
    color: {c["selectionText"]} !important;
}}

[class*="menu_"] [class*="focused_"] *,
[role="menuitem"]:hover * {{
    color: {c["selectionText"]} !important;
}}

/* Tooltips -> iconic Win2000 pale yellow #FFFFE1 */
[class*="tooltip_"],
[role="tooltip"] {{
    background-color: {c["tooltipBg"]} !important;
    color: {c["tooltipText"]} !important;
    border: 1px solid {c["tooltipBorder"]} !important;
    box-shadow: none !important;
}}

[class*="tooltipPointer_"] {{
    display: none !important;
}}

/* Classic Win2000 Scrollbars (checkerboard dither track + raised 2px thumb) */
::-webkit-scrollbar {{
    width: 16px !important;
    height: 16px !important;
}}

::-webkit-scrollbar-track {{
    background-color: {c["faceAlt"]} !important;
    background-image: {dither_svg} !important;
    border-radius: 0px !important;
}}

::-webkit-scrollbar-thumb {{
    background-color: {c["face"]} !important;
    border: 1px solid {c["bevelDark"]} !important;
    box-shadow: {bevel_out_thin} !important;
    border-radius: 0px !important;
}}

::-webkit-scrollbar-thumb:hover {{
    background-color: {c["faceHover"]} !important;
}}

::-webkit-scrollbar-corner {{
    background-color: {c["face"]} !important;
}}
"""


def _slate_night_theme_css(c: dict[str, str], version: str) -> str:
    """Win2000 NT Workstation dark palette (matched to Plasma2000 Slate Night VS Code & Plasma2000-NT terminals)."""
    bg_chat = "#0C111B"
    bg_sidebar = "#0F1522"
    bg_rail = "#111826"
    bg_elevated = "#141B29"
    bg_button = "#182235"
    bg_button_hover = "#202D45"
    bg_hover = "#1A2438"
    bg_code = "#090D16"
    fg_main = "#DDE3EC"
    fg_muted = "#9BA9C2"
    fg_disabled = "#687791"
    accent_sky = "#A6CAF0"
    border_hi = "#3A475E"
    border_hi_inner = "#273347"
    border_lo = "#05080F"
    border_lo_inner = "#0A0F1A"

    bevel_out = (
        f"inset 1px 1px 0 {border_hi}, "
        f"inset -1px -1px 0 {border_lo}, "
        f"inset 2px 2px 0 {border_hi_inner}, "
        f"inset -2px -2px 0 {border_lo_inner}"
    )
    bevel_out_thin = f"inset 1px 1px 0 {border_hi}, inset -1px -1px 0 {border_lo}"
    bevel_in = (
        f"inset 1px 1px 0 {border_lo}, "
        f"inset -1px -1px 0 {border_hi}, "
        f"inset 2px 2px 0 {border_lo_inner}, "
        f"inset -2px -2px 0 {border_hi_inner}"
    )

    return f"""/**
 * @name Plasma2000 Slate Night
 * @description Windows 2000 Workstation Dark theme (0px corners, 2px slate bevels, #0C111B chat, crisp Win2000 typography & bold sky-blue usernames — matched to Plasma2000 Slate Night IDE & Plasma2000-NT terminals).
 * @author Plasma2000 Contributors
 * @version {version}
 * @source https://github.com/pargee/plasma2000
 */

:root,
.theme-light,
.theme-dark,
.theme-darker,
.theme-midnight,
.visual-refresh {{
    /* Typography */
    --font-primary: "Liberation Sans", "Noto Sans", sans-serif !important;
    --font-display: "Liberation Sans", "Noto Sans", sans-serif !important;
    --font-headline: "Liberation Sans", "Noto Sans", sans-serif !important;
    --font-code: "Liberation Mono", "DejaVu Sans Mono", monospace !important;

    /* 0px Classic Win2000 Corners */
    --radius-none: 0px !important;
    --radius-xs: 0px !important;
    --radius-sm: 0px !important;
    --radius-md: 0px !important;
    --radius-lg: 0px !important;
    --radius-xl: 0px !important;
    --radius-xxl: 0px !important;
    --radius-round: 0px !important;

    /* Visual Refresh Semantic Surfaces */
    --bg-base-primary: {bg_sidebar} !important;
    --bg-base-secondary: {bg_rail} !important;
    --bg-base-tertiary: {bg_code} !important;
    --bg-overlay-app-frame: {bg_rail} !important;
    --bg-surface-overlay: {bg_elevated} !important;
    --bg-surface-raised: {bg_button} !important;
    --bg-brand: {c["selectionBg"]} !important;

    --background-base-low: {bg_sidebar} !important;
    --background-base-lower: {bg_rail} !important;
    --background-base-lowest: {bg_code} !important;
    --background-surface-high: {bg_elevated} !important;
    --background-surface-higher: {bg_button} !important;
    --background-surface-highest: {bg_button_hover} !important;
    --background-brand: {c["selectionBg"]} !important;

    --chat-background-default: {bg_chat} !important;
    --channeltextarea-background: {bg_code} !important;
    --input-background: {bg_code} !important;
    --input-background-default: {bg_code} !important;
    --input-border-default: {border_hi} !important;
    --input-border-active: {accent_sky} !important;
    --input-text-default: {fg_main} !important;
    --input-placeholder-text-default: {fg_muted} !important;

    /* Classic Discord Surface Tokens */
    --background-primary: {bg_chat} !important;
    --background-secondary: {bg_sidebar} !important;
    --background-secondary-alt: {bg_rail} !important;
    --background-tertiary: {bg_code} !important;
    --background-floating: {bg_elevated} !important;
    --background-accent: {c["selectionBg"]} !important;
    --background-nested-floating: {bg_code} !important;
    --background-mentioned: rgba(166, 202, 240, 0.12) !important;
    --background-mentioned-hover: rgba(166, 202, 240, 0.20) !important;
    --background-message-hover: {bg_hover} !important;
    --background-modifier-hover: {bg_hover} !important;
    --background-modifier-active: #1E2D47 !important;
    --background-modifier-selected: {c["selectionBg"]} !important;
    --background-modifier-accent: {border_hi} !important;
    --home-background: {bg_sidebar} !important;
    --modal-background: {bg_elevated} !important;
    --modal-footer-background: {bg_rail} !important;
    --card-primary-bg: {bg_elevated} !important;
    --card-secondary-bg: {bg_sidebar} !important;
    --bg-mod-faint: {bg_sidebar} !important;
    --bg-mod-subtle: {bg_hover} !important;
    --bg-mod-normal: {bg_button} !important;
    --bg-mod-strong: {bg_button_hover} !important;

    /* Visual Refresh + Classic Text & Icons */
    --text-primary: {fg_main} !important;
    --text-default: {fg_main} !important;
    --text-normal: {fg_main} !important;
    --text-strong: #FFFFFF !important;
    --text-secondary: {fg_muted} !important;
    --text-tertiary: {fg_muted} !important;
    --text-subtle: {fg_muted} !important;
    --text-muted: {fg_muted} !important;
    --text-link: {accent_sky} !important;
    --text-positive: #5CE08A !important;
    --text-warning: #F5C26B !important;
    --text-danger: #FF7585 !important;
    --text-brand: {accent_sky} !important;
    --header-primary: #F0F4FA !important;
    --header-secondary: {fg_muted} !important;
    --channels-default: #C8D2E2 !important;
    --channel-icon: {fg_muted} !important;
    --interactive-normal: #C8D2E2 !important;
    --interactive-hover: #FFFFFF !important;
    --interactive-active: #FFFFFF !important;
    --interactive-muted: {fg_disabled} !important;
    --interactive-text-default: #C8D2E2 !important;
    --interactive-text-hover: #FFFFFF !important;
    --interactive-text-active: #FFFFFF !important;
    --interactive-text-muted: {fg_disabled} !important;
    --interactive-icon-default: #C8D2E2 !important;
    --interactive-icon-hover: #FFFFFF !important;
    --interactive-icon-active: #FFFFFF !important;
    --interactive-icon-muted: {fg_disabled} !important;
    --icon-default: #C8D2E2 !important;
    --icon-strong: #FFFFFF !important;
    --icon-subtle: {fg_muted} !important;
    --icon-muted: {fg_disabled} !important;
    --icon-primary: {fg_main} !important;
    --icon-secondary: {fg_muted} !important;
    --icon-tertiary: {fg_disabled} !important;

    /* Win2000 Navy & Sky-Blue Accents + Controls */
    --brand-360: {accent_sky} !important;
    --brand-400: #5B9BF8 !important;
    --brand-500: {c["selectionAlt"]} !important;
    --brand-560: {c["selectionBg"]} !important;
    --brand-600: #061A4D !important;
    --control-brand-foreground: {accent_sky} !important;
    --control-brand-foreground-new: {accent_sky} !important;
    --control-primary-background-default: {c["selectionBg"]} !important;
    --control-primary-background-hover: {c["selectionAlt"]} !important;
    --control-primary-background-active: #061A4D !important;
    --control-primary-text-default: #FFFFFF !important;
    --control-secondary-background-default: {bg_button} !important;
    --control-secondary-background-hover: {bg_button_hover} !important;
    --control-secondary-text-default: {fg_main} !important;
    --mention-background: rgba(58, 110, 165, 0.35) !important;
    --mention-foreground: {accent_sky} !important;
    --focus-primary: #5B9BF8 !important;

    /* Borders & Dividers */
    --border-subtle: {border_hi_inner} !important;
    --border-normal: {border_hi} !important;
    --border-strong: #50607A !important;
    --border-faint: #1B2538 !important;
    --background-code: {bg_code} !important;

    /* Buttons */
    --button-secondary-background: {bg_button} !important;
    --button-secondary-background-hover: {bg_button_hover} !important;
    --button-secondary-background-active: {bg_rail} !important;
    --button-filled-brand-background: {c["selectionBg"]} !important;
    --button-filled-brand-background-hover: {c["selectionAlt"]} !important;
    --button-filled-brand-text: #FFFFFF !important;

    /* Scrollbars */
    --scrollbar-thin-thumb: {bg_button} !important;
    --scrollbar-thin-track: {bg_code} !important;
    --scrollbar-auto-thumb: {bg_button} !important;
    --scrollbar-auto-track: {bg_code} !important;

    /* Crisp Workstation Elevation */
    --elevation-stroke: 0 0 0 1px {border_hi} !important;
    --elevation-low: none !important;
    --elevation-medium: {bevel_out} !important;
    --elevation-high: {bevel_out} !important;
}}

/* Universal 0px Win2000 sharpness */
#app-mount *:not(svg):not(svg *),
#app-mount *::before,
#app-mount *::after {{
    border-radius: 0px !important;
}}

[class*="status_"][class*="dot_"],
[class*="dots_"] * {{
    border-radius: 50% !important;
}}

{_shared_typography_css(c, is_dark=True)}

/* Top bar & headers */
.visual-refresh [class*="bar_"][class*="base_"],
.visual-refresh div[class^="bar_"],
section[class*="title_"],
header[class*="header_"] {{
    background-color: {bg_rail} !important;
    border-bottom: 1px solid {border_hi} !important;
}}

nav[aria-label="Servers sidebar"],
[class*="guilds_"] {{
    background-color: {bg_rail} !important;
    border-right: 1px solid {border_hi} !important;
}}

[class*="childWrapper_"] {{
    background-color: {c["selectionBg"]} !important;
    color: #FFFFFF !important;
    box-shadow: {bevel_out} !important;
}}

[class*="unreadMentionsBar_"],
[class*="unreadMentionsIndicator"] [class*="bar_"] {{
    background-color: {c["selectionBg"]} !important;
    color: #FFFFFF !important;
    box-shadow: {bevel_out_thin} !important;
}}

[class*="sidebar_"],
[class*="sidebarList_"],
[class*="privateChannels_"] {{
    background-color: {bg_sidebar} !important;
    border-right: 1px solid {border_hi} !important;
}}

[class*="privateChannels_"] [class*="searchBar_"] {{
    background-color: {bg_sidebar} !important;
    box-shadow: none !important;
    border-bottom: 1px solid {border_hi_inner} !important;
    padding: 6px 8px !important;
}}

[class*="privateChannels_"] [class*="searchBar_"] button,
[class*="searchBarComponent_"] {{
    background-color: {bg_code} !important;
    color: {fg_muted} !important;
    box-shadow: {bevel_in} !important;
    border: none !important;
    padding: 4px 8px !important;
    text-align: left !important;
}}

[class*="peopleColumn_"] [class*="searchBar_"],
[class*="search_"] [class*="searchBar_"],
[class*="searchBar_"]:has(input) {{
    background-color: {bg_code} !important;
    color: {fg_main} !important;
    box-shadow: {bevel_in} !important;
    border: none !important;
}}

[class*="searchBar_"] input,
[class*="searchBar_"] [class*="inner_"],
[class*="searchBar_"] [class*="iconLayout_"],
[class*="search_"] [class*="DraftEditor"],
[class*="search_"] [class*="public-DraftEditor"] {{
    background-color: transparent !important;
    box-shadow: none !important;
    border: none !important;
    color: {fg_main} !important;
}}

/* Bottom-left User & Voice Panel Dock */
[class*="panels_"] {{
    background-color: {bg_rail} !important;
    border-top: 1px solid {border_hi} !important;
    box-shadow: {bevel_out} !important;
}}

[class*="panels_"] [class*="wrapper_"],
[class*="panels_"] [class*="container_"],
[class*="panels_"] [class*="connection_"] {{
    background-color: {bg_rail} !important;
}}

[class*="actionButtons_"] button {{
    background-color: {bg_button} !important;
    color: {fg_main} !important;
    border: none !important;
    box-shadow: {bevel_out} !important;
}}

[class*="actionButtons_"] button:hover {{
    background-color: {bg_button_hover} !important;
}}

/* Active channel / DM selection -> Win2000 Navy with sky-blue left accent */
[class*="modeSelected_"] [class*="link_"],
[class*="channel_"] [aria-selected="true"],
[class*="selected_"][class*="interactive_"],
[class*="privateChannels_"] [class*="selected_"] {{
    background-color: {c["selectionBg"]} !important;
    color: #FFFFFF !important;
    box-shadow: inset 3px 0 0 {accent_sky} !important;
}}

[class*="modeSelected_"] [class*="link_"] *,
[class*="channel_"] [aria-selected="true"] *,
[class*="selected_"][class*="interactive_"] *,
[class*="privateChannels_"] [class*="selected_"] * {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}}

/* Friends header tabs & Add Friend button */
[class*="tabBar_"] [class*="item_"][aria-selected="true"],
[class*="tabBar_"] [class*="item_"][class*="selected_"] {{
    background-color: {c["selectionBg"]} !important;
    color: #FFFFFF !important;
    box-shadow: {bevel_in} !important;
}}

[class*="tabBar_"] [class*="addFriend_"],
[class*="addFriend_"] {{
    background-color: {c["selectionBg"]} !important;
    color: #FFFFFF !important;
    box-shadow: {bevel_out} !important;
}}

[class*="tabBar_"] [class*="addFriend_"]:hover,
[class*="addFriend_"]:hover {{
    background-color: {c["selectionAlt"]} !important;
}}

/* Sunken chat viewport, friends list & composer */
main[class*="chatContent_"],
[class*="messagesWrapper_"],
[class*="peopleColumn_"] {{
    background-color: {bg_chat} !important;
    box-shadow: {bevel_in} !important;
}}

[class*="message_"] [class*="username_"]:not([style*="color"]),
[class*="headerText_"] [class*="username_"]:not([style*="color"]) {{
    color: {accent_sky} !important;
}}

/* Squared Date Dividers & Reactions */
[class*="divider_"][class*="hasContent_"] {{
    border-top: 1px solid {border_hi} !important;
}}

[class*="divider_"] [class*="content_"] {{
    background-color: {bg_button} !important;
    color: {fg_main} !important;
    border: 1px solid {border_hi} !important;
    box-shadow: {bevel_out_thin} !important;
    padding: 1px 8px !important;
}}

[class*="reaction_"],
[class*="reactionBtn_"] {{
    background-color: {bg_button} !important;
    border: none !important;
    box-shadow: {bevel_out_thin} !important;
    color: {fg_main} !important;
}}

[class*="nowPlayingColumn_"],
[class*="nowPlayingColumn_"] [class*="container_"],
[class*="nowPlayingColumn_"] [class*="scroller_"] {{
    background-color: {bg_sidebar} !important;
}}

[class*="channelTextArea_"] [class*="scrollableContainer_"],
[class*="channelTextArea_"],
input[type="text"],
input[type="search"],
input[type="password"],
textarea {{
    background-color: {bg_code} !important;
    color: {fg_main} !important;
    border: none !important;
    box-shadow: {bevel_in} !important;
}}

aside[class*="membersWrap_"],
[class*="members_"] {{
    background-color: {bg_sidebar} !important;
    border-left: 1px solid {border_hi} !important;
}}

[class*="markup_"] pre,
[class*="markup_"] code {{
    background-color: {bg_code} !important;
    border: 1px solid {border_hi_inner} !important;
}}

[class*="embedFull_"] {{
    background-color: {bg_elevated} !important;
    border-top: 1px solid {border_hi} !important;
    border-right: 1px solid {border_hi} !important;
    border-bottom: 1px solid {border_hi} !important;
}}

/* Beveled Workstation Buttons */
button[class*="lookFilled_"],
button[class*="lookOutlined_"],
button[class*="button_"][class*="filled_"] {{
    background-color: {bg_button} !important;
    color: {fg_main} !important;
    border: none !important;
    box-shadow: {bevel_out} !important;
}}

button[class*="lookFilled_"]:hover,
button[class*="lookOutlined_"]:hover,
button[class*="button_"][class*="filled_"]:hover {{
    background-color: {bg_button_hover} !important;
}}

button[class*="lookFilled_"]:active,
button[class*="lookOutlined_"]:active,
button[class*="button_"][class*="filled_"]:active {{
    background-color: {bg_rail} !important;
    box-shadow: {bevel_in} !important;
}}

/* Context Menus, Popouts & Modals */
[class*="menu_"],
[role="menu"],
[role="dialog"],
[class*="popout_"],
[class*="userPopoutOuter_"] {{
    background-color: {bg_elevated} !important;
    color: {fg_main} !important;
    border: none !important;
    box-shadow: {bevel_out} !important;
}}

[class*="menu_"] [class*="focused_"],
[role="menuitem"]:hover,
[role="menuitem"][aria-selected="true"] {{
    background-color: {c["selectionBg"]} !important;
    color: #FFFFFF !important;
}}

/* Tooltips */
[class*="tooltip_"],
[role="tooltip"] {{
    background-color: {bg_elevated} !important;
    color: {fg_main} !important;
    border: 1px solid {accent_sky} !important;
    box-shadow: none !important;
}}

[class*="tooltipPointer_"] {{
    display: none !important;
}}

/* Classic Squared Scrollbars */
::-webkit-scrollbar {{
    width: 14px !important;
    height: 14px !important;
}}

::-webkit-scrollbar-track {{
    background-color: {bg_code} !important;
    border-left: 1px solid {border_hi_inner} !important;
    border-radius: 0px !important;
}}

::-webkit-scrollbar-thumb {{
    background-color: {bg_button} !important;
    border: 1px solid {border_lo} !important;
    box-shadow: {bevel_out_thin} !important;
    border-radius: 0px !important;
}}

::-webkit-scrollbar-thumb:hover {{
    background-color: {bg_button_hover} !important;
}}

::-webkit-scrollbar-corner {{
    background-color: {bg_rail} !important;
}}
"""


def generate_discord(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    c = tokens["colors"]
    version = tokens["meta"].get("version", "0.2.0")
    out_dir = ensure_dir(out_root / "apps" / "discord")

    write_text(out_dir / "Plasma2000-Classic.theme.css", _classic_theme_css(c, version))
    write_text(out_dir / "Plasma2000-SlateNight.theme.css", _slate_night_theme_css(c, version))

    readme = """Plasma2000 Discord / Vesktop / Vencord Theme Pack
=================================================

Includes two toggleable .theme.css variants generated from tokens/plasma2000-light.json:
  - Plasma2000-Classic.theme.css    Authentic Windows 2000 Light (#D4D0C8 chrome + sunken #FFFFFF chat)
  - Plasma2000-SlateNight.theme.css NT Workstation Dark (#0C111B chat + 2px slate bevels + #0A246A navy)

Install automatically into detected Vesktop / Vencord / Equibop / BetterDiscord directories:
  ./install.sh --discord

Then enable either theme in:
  Settings -> Vencord -> Themes -> Local Themes
"""
    write_text(out_dir / "README.txt", readme)
    return out_dir
