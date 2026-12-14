"""Generate KDE Plasma 6 color scheme (.colors) from Plasma2000 tokens."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from common import DIST_DIR, hex_to_rgb_csv, write_text


def generate_color_scheme(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    c = tokens["colors"]
    rgb = hex_to_rgb_csv

    scheme_id = meta["id"]
    display_name = meta["displayName"]

    content = f"""[ColorEffects:Disabled]
Color={rgb(c["face"])}
ColorAmount=0
ColorEffect=0
ContrastAmount=0.55
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=false
Color={rgb(c["bevelShadow"])}
ColorAmount=0.025
ColorEffect=2
ContrastAmount=0.1
ContrastEffect=2
Enable=false
IntensityAmount=0
IntensityEffect=0

[Colors:Button]
BackgroundAlternate={rgb(c["faceAlt"])}
BackgroundNormal={rgb(c["face"])}
DecorationFocus={rgb(c["focus"])}
DecorationHover={rgb(c["hover"])}
ForegroundActive={rgb(c["focus"])}
ForegroundInactive={rgb(c["textDisabled"])}
ForegroundLink={rgb(c["link"])}
ForegroundNegative={rgb(c["negative"])}
ForegroundNeutral={rgb(c["neutral"])}
ForegroundNormal={rgb(c["text"])}
ForegroundPositive={rgb(c["positive"])}
ForegroundVisited={rgb(c["visited"])}

[Colors:Complementary]
BackgroundAlternate={rgb(c["complementaryAlt"])}
BackgroundNormal={rgb(c["complementaryBg"])}
DecorationFocus={rgb(c["hover"])}
DecorationHover={rgb(c["titleActiveEnd"])}
ForegroundActive={rgb(c["complementaryText"])}
ForegroundInactive={rgb(c["complementaryMuted"])}
ForegroundLink={rgb(c["bevelHighlight"])}
ForegroundNegative=255,102,102
ForegroundNeutral=255,212,102
ForegroundNormal={rgb(c["complementaryText"])}
ForegroundPositive=102,224,102
ForegroundVisited={rgb(c["complementaryMuted"])}

[Colors:Header]
BackgroundAlternate={rgb(c["faceAlt"])}
BackgroundNormal={rgb(c["face"])}
DecorationFocus={rgb(c["focus"])}
DecorationHover={rgb(c["hover"])}
ForegroundActive={rgb(c["focus"])}
ForegroundInactive={rgb(c["textMuted"])}
ForegroundLink={rgb(c["link"])}
ForegroundNegative={rgb(c["negative"])}
ForegroundNeutral={rgb(c["neutral"])}
ForegroundNormal={rgb(c["text"])}
ForegroundPositive={rgb(c["positive"])}
ForegroundVisited={rgb(c["visited"])}

[Colors:Header][Inactive]
BackgroundAlternate={rgb(c["faceAlt"])}
BackgroundNormal={rgb(c["face"])}
DecorationFocus={rgb(c["focus"])}
DecorationHover={rgb(c["hover"])}
ForegroundActive={rgb(c["focus"])}
ForegroundInactive={rgb(c["textDisabled"])}
ForegroundLink={rgb(c["link"])}
ForegroundNegative={rgb(c["negative"])}
ForegroundNeutral={rgb(c["neutral"])}
ForegroundNormal={rgb(c["textMuted"])}
ForegroundPositive={rgb(c["positive"])}
ForegroundVisited={rgb(c["visited"])}

[Colors:Selection]
BackgroundAlternate={rgb(c["selectionAlt"])}
BackgroundNormal={rgb(c["selectionBg"])}
DecorationFocus={rgb(c["selectionAlt"])}
DecorationHover={rgb(c["selectionAlt"])}
ForegroundActive={rgb(c["selectionText"])}
ForegroundInactive={rgb(c["selectionTextInactive"])}
ForegroundLink=255,255,160
ForegroundNegative=255,128,128
ForegroundNeutral=255,216,112
ForegroundNormal={rgb(c["selectionText"])}
ForegroundPositive=128,255,128
ForegroundVisited={rgb(c["selectionTextInactive"])}

[Colors:Tooltip]
BackgroundAlternate={rgb(c["tooltipAlt"])}
BackgroundNormal={rgb(c["tooltipBg"])}
DecorationFocus={rgb(c["focus"])}
DecorationHover={rgb(c["hover"])}
ForegroundActive={rgb(c["focus"])}
ForegroundInactive={rgb(c["textMuted"])}
ForegroundLink={rgb(c["link"])}
ForegroundNegative={rgb(c["negative"])}
ForegroundNeutral={rgb(c["neutral"])}
ForegroundNormal={rgb(c["tooltipText"])}
ForegroundPositive={rgb(c["positive"])}
ForegroundVisited={rgb(c["visited"])}

[Colors:View]
BackgroundAlternate={rgb(c["viewAlt"])}
BackgroundNormal={rgb(c["viewBg"])}
DecorationFocus={rgb(c["focus"])}
DecorationHover={rgb(c["hover"])}
ForegroundActive={rgb(c["focus"])}
ForegroundInactive={rgb(c["textMuted"])}
ForegroundLink={rgb(c["link"])}
ForegroundNegative={rgb(c["negative"])}
ForegroundNeutral={rgb(c["neutral"])}
ForegroundNormal={rgb(c["text"])}
ForegroundPositive={rgb(c["positive"])}
ForegroundVisited={rgb(c["visited"])}

[Colors:Window]
BackgroundAlternate={rgb(c["faceAlt"])}
BackgroundNormal={rgb(c["face"])}
DecorationFocus={rgb(c["focus"])}
DecorationHover={rgb(c["hover"])}
ForegroundActive={rgb(c["focus"])}
ForegroundInactive={rgb(c["textMuted"])}
ForegroundLink={rgb(c["link"])}
ForegroundNegative={rgb(c["negative"])}
ForegroundNeutral={rgb(c["neutral"])}
ForegroundNormal={rgb(c["text"])}
ForegroundPositive={rgb(c["positive"])}
ForegroundVisited={rgb(c["visited"])}

[General]
ColorScheme={scheme_id}
Name={display_name}
accentActiveTitlebar=false
accentInactiveTitlebar=false
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={rgb(c["titleActiveStart"])}
activeBlend={rgb(c["titleActiveEnd"])}
activeForeground={rgb(c["titleActiveText"])}
inactiveBackground={rgb(c["titleInactiveStart"])}
inactiveBlend={rgb(c["titleInactiveEnd"])}
inactiveForeground={rgb(c["titleInactiveText"])}
"""
    out_path = out_root / "color-schemes" / f"{scheme_id}.colors"
    write_text(out_path, content)
    return out_path
