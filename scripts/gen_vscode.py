"""Generate the Plasma2000 VS Code & Antigravity IDE color theme extension."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_json


def _classic_light_theme(c: dict[str, str]) -> dict[str, Any]:
    """Authentic Win2000 #D4D0C8 chrome + crisp Visual Studio 2000 light editor."""
    return {
        "name": "Plasma2000 Classic",
        "type": "light",
        "semanticHighlighting": True,
        "colors": {
            # Base chrome
            "focusBorder": c["focus"],
            "foreground": c["text"],
            "disabledForeground": c["textDisabled"],
            "widget.border": c["bevelDark"],
            "widget.shadow": "#00000000",
            "selection.background": "#0A246A44",
            "descriptionForeground": c["textMuted"],
            "errorForeground": c["negative"],
            "icon.foreground": c["text"],

            # Titlebar & Menu
            "titleBar.activeBackground": c["titleActiveStart"],
            "titleBar.activeForeground": c["titleActiveText"],
            "titleBar.inactiveBackground": c["titleInactiveStart"],
            "titleBar.inactiveForeground": c["titleInactiveText"],
            "titleBar.border": c["bevelDark"],
            "menubar.selectionBackground": c["selectionBg"],
            "menubar.selectionForeground": c["selectionText"],
            "menu.background": c["face"],
            "menu.foreground": c["text"],
            "menu.selectionBackground": c["selectionBg"],
            "menu.selectionForeground": c["selectionText"],
            "menu.separatorBackground": c["bevelShadow"],
            "menu.border": c["bevelDark"],

            # Activity Bar & Side Bar
            "activityBar.background": c["face"],
            "activityBar.foreground": c["text"],
            "activityBar.inactiveForeground": c["textMuted"],
            "activityBar.activeBorder": c["focus"],
            "activityBar.activeBackground": c["bevelLight"],
            "activityBar.border": c["bevelShadow"],
            "activityBarBadge.background": c["selectionBg"],
            "activityBarBadge.foreground": c["selectionText"],

            "sideBar.background": c["face"],
            "sideBar.foreground": c["text"],
            "sideBar.border": c["bevelShadow"],
            "sideBarTitle.foreground": c["text"],
            "sideBarSectionHeader.background": c["faceAlt"],
            "sideBarSectionHeader.foreground": c["text"],
            "sideBarSectionHeader.border": c["bevelShadow"],

            # Lists & Trees (Win2000 navy active / #D4D0C8 inactive)
            "list.activeSelectionBackground": c["selectionBg"],
            "list.activeSelectionForeground": c["selectionText"],
            "list.inactiveSelectionBackground": c["selectionInactiveBg"],
            "list.inactiveSelectionForeground": c["selectionTextInactive"],
            "list.hoverBackground": c["hoverBg"],
            "list.hoverForeground": c["text"],
            "list.focusOutline": c["focus"],
            "tree.indentGuidesStroke": c["bevelShadow"],

            # Editor Groups & Tabs
            "editorGroupHeader.tabsBackground": c["face"],
            "editorGroupHeader.tabsBorder": c["bevelShadow"],
            "editorGroup.border": c["bevelShadow"],
            "tab.activeBackground": c["viewBg"],
            "tab.activeForeground": c["text"],
            "tab.activeBorderTop": c["focus"],
            "tab.inactiveBackground": c["face"],
            "tab.inactiveForeground": c["textMuted"],
            "tab.hoverBackground": c["faceHover"],
            "tab.border": c["bevelShadow"],

            # Editor Surface
            "editor.background": c["viewBg"],
            "editor.foreground": c["text"],
            "editorLineNumber.foreground": "#706E68",
            "editorLineNumber.activeForeground": c["focus"],
            "editorCursor.foreground": c["focus"],
            "editor.lineHighlightBackground": "#EDF4FC",
            "editor.selectionBackground": "#B5D2F4",
            "editor.inactiveSelectionBackground": "#E0DDD6",
            "editor.findMatchBackground": "#FFE066",
            "editor.findMatchHighlightBackground": "#FFF2B2",
            "editorIndentGuide.background1": "#E4E1DA",
            "editorIndentGuide.activeBackground1": "#808080",
            "editorWidget.background": c["face"],
            "editorWidget.border": c["bevelDark"],
            "editorHoverWidget.background": c["tooltipBg"],
            "editorHoverWidget.foreground": c["tooltipText"],
            "editorHoverWidget.border": c["tooltipBorder"],
            "editorSuggestWidget.background": c["viewBg"],
            "editorSuggestWidget.border": c["bevelDark"],
            "editorSuggestWidget.selectedBackground": c["selectionBg"],
            "editorSuggestWidget.selectedForeground": c["selectionText"],

            # Buttons, Inputs, Dropdowns
            "button.background": c["face"],
            "button.foreground": c["text"],
            "button.hoverBackground": c["faceHover"],
            "button.border": c["bevelDark"],
            "button.secondaryBackground": c["faceAlt"],
            "button.secondaryForeground": c["text"],
            "input.background": c["viewBg"],
            "input.foreground": c["text"],
            "input.border": c["bevelShadow"],
            "input.placeholderForeground": c["textDisabled"],
            "dropdown.background": c["viewBg"],
            "dropdown.foreground": c["text"],
            "dropdown.border": c["bevelShadow"],

            # Panel & Integrated Terminal (Plasma2000-NT harmonized)
            "panel.background": c["face"],
            "panel.border": c["bevelShadow"],
            "panelTitle.activeBorder": c["focus"],
            "panelTitle.activeForeground": c["text"],
            "panelTitle.inactiveForeground": c["textMuted"],
            "terminal.background": "#0C111B",
            "terminal.foreground": "#DDE3EC",
            "terminal.selectionBackground": "#1F4A85",
            "terminal.ansiBlack": "#1A2233",
            "terminal.ansiRed": "#E05263",
            "terminal.ansiGreen": "#4EC98B",
            "terminal.ansiYellow": "#E5C06B",
            "terminal.ansiBlue": "#5B9BF8",
            "terminal.ansiMagenta": "#B688F2",
            "terminal.ansiCyan": "#4AC6D2",
            "terminal.ansiWhite": "#D4D0C8",
            "terminal.ansiBrightBlack": "#6B7A94",
            "terminal.ansiBrightRed": "#FF7585",
            "terminal.ansiBrightGreen": "#72E3A8",
            "terminal.ansiBrightYellow": "#FFE08A",
            "terminal.ansiBrightBlue": "#A6CAF0",
            "terminal.ansiBrightMagenta": "#D2B0FF",
            "terminal.ansiBrightCyan": "#7CE3EE",
            "terminal.ansiBrightWhite": "#F7F9FC",

            # Status Bar
            "statusBar.background": c["face"],
            "statusBar.foreground": c["text"],
            "statusBar.border": c["bevelShadow"],
            "statusBar.noFolderBackground": c["face"],
            "statusBar.debuggingBackground": c["titleActiveStart"],
            "statusBar.debuggingForeground": c["titleActiveText"],
            "statusBarItem.remoteBackground": c["faceAlt"],
            "statusBarItem.remoteForeground": c["text"],
            "statusBarItem.remoteHoverBackground": c["selectionBg"],
            "statusBarItem.remoteHoverForeground": c["selectionText"],

            "scrollbar.shadow": "#00000000",
            "scrollbarSlider.background": "#80808080",
            "scrollbarSlider.hoverBackground": "#808080B0",
            "scrollbarSlider.activeBackground": "#0A246AB0",
            "badge.background": c["selectionBg"],
            "badge.foreground": c["selectionText"],
            "progressBar.background": c["selectionBg"],
        },
        "tokenColors": [
            {"scope": ["comment", "punctuation.definition.comment"], "settings": {"foreground": "#0D7A3A", "fontStyle": "italic"}},
            {"scope": ["keyword", "storage.type", "storage.modifier"], "settings": {"foreground": "#0A246A", "fontStyle": "bold"}},
            {"scope": ["string", "string.quoted"], "settings": {"foreground": "#A31515"}},
            {"scope": ["constant.numeric", "constant.language", "constant.character"], "settings": {"foreground": "#7A28A8"}},
            {"scope": ["entity.name.type", "entity.name.class", "support.type", "support.class"], "settings": {"foreground": "#0E7684", "fontStyle": "bold"}},
            {"scope": ["entity.name.function", "support.function"], "settings": {"foreground": "#663C00"}},
            {"scope": ["variable", "variable.parameter"], "settings": {"foreground": "#000000"}},
            {"scope": ["entity.name.tag"], "settings": {"foreground": "#800000"}},
            {"scope": ["entity.other.attribute-name"], "settings": {"foreground": "#0A3A9C"}},
            {"scope": ["markup.heading"], "settings": {"foreground": "#0A246A", "fontStyle": "bold"}},
            {"scope": ["markup.inline.raw", "markup.fenced_code"], "settings": {"foreground": "#0E6874"}},
        ],
    }


def _slate_night_theme(c: dict[str, str]) -> dict[str, Any]:
    """Ghostty-matched modern Windows 2000 Workstation Dark IDE theme."""
    return {
        "name": "Plasma2000 Slate Night",
        "type": "dark",
        "semanticHighlighting": True,
        "colors": {
            "focusBorder": "#5B9BF8",
            "foreground": "#DDE3EC",
            "disabledForeground": "#6B7A94",
            "widget.border": "#50607A",
            "widget.shadow": "#00000000",
            "selection.background": "#1F4A85",
            "descriptionForeground": "#9AA8BE",
            "errorForeground": "#FF7585",
            "icon.foreground": "#C8D2E2",

            # Win2000 navy titlebar & crisp workstation dividers
            "titleBar.activeBackground": c["titleActiveStart"],
            "titleBar.activeForeground": c["titleActiveText"],
            "titleBar.inactiveBackground": "#2A3242",
            "titleBar.inactiveForeground": "#B8C2D2",
            "titleBar.border": "#50607A",
            "menubar.selectionBackground": "#3A6EA5",
            "menubar.selectionForeground": "#FFFFFF",
            "menu.background": "#141B29",
            "menu.foreground": "#DDE3EC",
            "menu.selectionBackground": "#0A246A",
            "menu.selectionForeground": "#FFFFFF",
            "menu.separatorBackground": "#3D4B63",
            "menu.border": "#7A8CA8",

            # Deep NT Workstation chrome with crisp 1px slate borders
            "activityBar.background": "#111826",
            "activityBar.foreground": "#F0F4FA",
            "activityBar.inactiveForeground": "#6B7A94",
            "activityBar.activeBorder": "#A6CAF0",
            "activityBar.activeBackground": "#1A2C4E",
            "activityBar.border": "#3A475E",
            "activityBarBadge.background": "#3A6EA5",
            "activityBarBadge.foreground": "#FFFFFF",

            "sideBar.background": "#0F1522",
            "sideBar.foreground": "#D4DCE8",
            "sideBar.border": "#3A475E",
            "sideBarTitle.foreground": "#A6CAF0",
            "sideBarSectionHeader.background": "#182235",
            "sideBarSectionHeader.foreground": "#DDE3EC",
            "sideBarSectionHeader.border": "#3A475E",

            "list.activeSelectionBackground": "#0A246A",
            "list.activeSelectionForeground": "#FFFFFF",
            "list.inactiveSelectionBackground": "#1E2D47",
            "list.inactiveSelectionForeground": "#DDE3EC",
            "list.hoverBackground": "#1A2438",
            "list.focusOutline": "#A6CAF0",
            "tree.indentGuidesStroke": "#2F3C52",

            # Tabs with Win2000 sky-blue top accent
            "editorGroupHeader.tabsBackground": "#111826",
            "editorGroupHeader.tabsBorder": "#3A475E",
            "editorGroup.border": "#3A475E",
            "tab.activeBackground": "#0C111B",
            "tab.activeForeground": "#FFFFFF",
            "tab.activeBorderTop": "#A6CAF0",
            "tab.inactiveBackground": "#131B2B",
            "tab.inactiveForeground": "#8896AE",
            "tab.hoverBackground": "#1B2538",
            "tab.border": "#2E3A4F",

            # Ghostty Plasma2000-NT matched editor surface
            "editor.background": "#0C111B",
            "editor.foreground": "#DDE3EC",
            "editorLineNumber.foreground": "#56647D",
            "editorLineNumber.activeForeground": "#A6CAF0",
            "editorCursor.foreground": "#A6CAF0",
            "editor.lineHighlightBackground": "#141D2E",
            "editor.selectionBackground": "#1F4A85CC",
            "editor.inactiveSelectionBackground": "#1F4A8566",
            "editor.findMatchBackground": "#3A6EA5AA",
            "editor.findMatchHighlightBackground": "#3A6EA555",
            "editorIndentGuide.background1": "#1F293D",
            "editorIndentGuide.activeBackground1": "#506488",
            "editorWidget.background": "#141B29",
            "editorWidget.border": "#7A8CA8",
            "editorHoverWidget.background": "#141B29",
            "editorHoverWidget.foreground": "#F0F4FA",
            "editorHoverWidget.border": "#A6CAF0",
            "editorSuggestWidget.background": "#0F1522",
            "editorSuggestWidget.border": "#7A8CA8",
            "editorSuggestWidget.selectedBackground": "#0A246A",
            "editorSuggestWidget.selectedForeground": "#FFFFFF",

            # Buttons & Inputs
            "button.background": "#0A246A",
            "button.foreground": "#FFFFFF",
            "button.hoverBackground": "#3A6EA5",
            "button.border": "#8FA6C8",
            "button.secondaryBackground": "#1B2538",
            "button.secondaryForeground": "#DDE3EC",
            "input.background": "#090D16",
            "input.foreground": "#F0F4FA",
            "input.border": "#4A5A75",
            "input.placeholderForeground": "#6B7A94",
            "dropdown.background": "#090D16",
            "dropdown.foreground": "#F0F4FA",
            "dropdown.border": "#4A5A75",

            # Panel & Integrated Terminal (identical to Ghostty Plasma2000-NT)
            "panel.background": "#0C111B",
            "panel.border": "#3A475E",
            "panelTitle.activeBorder": "#A6CAF0",
            "panelTitle.activeForeground": "#FFFFFF",
            "panelTitle.inactiveForeground": "#7A88A0",
            "terminal.background": "#0C111B",
            "terminal.foreground": "#DDE3EC",
            "terminal.selectionBackground": "#1F4A85",
            "terminal.ansiBlack": "#1A2233",
            "terminal.ansiRed": "#E05263",
            "terminal.ansiGreen": "#4EC98B",
            "terminal.ansiYellow": "#E5C06B",
            "terminal.ansiBlue": "#5B9BF8",
            "terminal.ansiMagenta": "#B688F2",
            "terminal.ansiCyan": "#4AC6D2",
            "terminal.ansiWhite": "#D4D0C8",
            "terminal.ansiBrightBlack": "#6B7A94",
            "terminal.ansiBrightRed": "#FF7585",
            "terminal.ansiBrightGreen": "#72E3A8",
            "terminal.ansiBrightYellow": "#FFE08A",
            "terminal.ansiBrightBlue": "#A6CAF0",
            "terminal.ansiBrightMagenta": "#D2B0FF",
            "terminal.ansiBrightCyan": "#7CE3EE",
            "terminal.ansiBrightWhite": "#F7F9FC",

            # Win2000 cobalt-navy status bar
            "statusBar.background": "#0A246A",
            "statusBar.foreground": "#FFFFFF",
            "statusBar.border": "#6078A0",
            "statusBar.noFolderBackground": "#0A246A",
            "statusBar.debuggingBackground": "#7A1C28",
            "statusBar.debuggingForeground": "#FFFFFF",
            "statusBarItem.remoteBackground": "#D4D0C8",
            "statusBarItem.remoteForeground": "#000000",
            "statusBarItem.remoteHoverBackground": "#ECE9E2",
            "statusBarItem.remoteHoverForeground": "#000000",
            "statusBarItem.hoverBackground": "#3A6EA5",
            "statusBarItem.hoverForeground": "#FFFFFF",

            "badge.background": "#3A6EA5",
            "badge.foreground": "#FFFFFF",
            "progressBar.background": "#A6CAF0",
        },
        "tokenColors": [
            {"scope": ["comment", "punctuation.definition.comment"], "settings": {"foreground": "#6B7A94", "fontStyle": "italic"}},
            {"scope": ["keyword", "storage.type", "storage.modifier"], "settings": {"foreground": "#5B9BF8", "fontStyle": "bold"}},
            {"scope": ["string", "string.quoted"], "settings": {"foreground": "#4EC98B"}},
            {"scope": ["constant.numeric", "constant.language", "constant.character"], "settings": {"foreground": "#B688F2"}},
            {"scope": ["entity.name.type", "entity.name.class", "support.type", "support.class"], "settings": {"foreground": "#7CE3EE", "fontStyle": "bold"}},
            {"scope": ["entity.name.function", "support.function"], "settings": {"foreground": "#E5C06B"}},
            {"scope": ["variable", "variable.parameter"], "settings": {"foreground": "#DDE3EC"}},
            {"scope": ["entity.name.tag"], "settings": {"foreground": "#FF7585"}},
            {"scope": ["entity.other.attribute-name"], "settings": {"foreground": "#A6CAF0"}},
            {"scope": ["markup.heading"], "settings": {"foreground": "#A6CAF0", "fontStyle": "bold"}},
            {"scope": ["markup.inline.raw", "markup.fenced_code"], "settings": {"foreground": "#72E3A8"}},
        ],
    }


def generate_vscode_theme(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    ext_dir = ensure_dir(out_root / "apps" / "vscode-extension" / "plasma2000-theme")
    themes_dir = ensure_dir(ext_dir / "themes")

    pkg = {
        "name": "plasma2000-theme",
        "displayName": "Plasma2000 Theme",
        "description": "Authentic Windows 2000 & Modern NT Workstation color themes for VS Code and Antigravity IDE",
        "version": meta["version"],
        "publisher": "plasma2000",
        "license": meta["license"],
        "engines": {"vscode": "^1.75.0"},
        "categories": ["Themes"],
        "contributes": {
            "themes": [
                {
                    "label": "Plasma2000 Classic",
                    "uiTheme": "vs",
                    "path": "./themes/plasma2000-classic.json",
                },
                {
                    "label": "Plasma2000 Slate Night",
                    "uiTheme": "vs-dark",
                    "path": "./themes/plasma2000-slate-night.json",
                },
            ]
        },
    }
    write_json(ext_dir / "package.json", pkg)
    write_json(themes_dir / "plasma2000-classic.json", _classic_light_theme(c))
    write_json(themes_dir / "plasma2000-slate-night.json", _slate_night_theme(c))
    return ext_dir
