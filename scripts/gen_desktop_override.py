"""Generate surgical user-local org.kde.desktopcontainment override removing desktop icon DropShadows.

Authentic Windows 2000 desktop icons render crisp white labels directly over the #3A6EA5
desktop background without modern blurred black DropShadow halos behind icons or text.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir


SYS_CONTAINMENT = Path("/usr/share/plasma/plasmoids/org.kde.desktopcontainment")


def generate_desktop_override(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path | None:
    _ = tokens
    if not SYS_CONTAINMENT.exists():
        return None

    dst = out_root / "plasma" / "plasmoids" / "org.kde.desktopcontainment"
    if dst.exists():
        shutil.rmtree(dst)
    ensure_dir(dst.parent)
    shutil.copytree(SYS_CONTAINMENT, dst)

    delegate = dst / "contents" / "ui" / "FolderItemDelegate.qml"
    if delegate.exists():
        src = delegate.read_text(encoding="utf-8")
        # 1. Disable blurred DropShadow behind desktop icon label text
        src = src.replace(
            "renderShadow: main.isOnRootView && !renaming",
            "renderShadow: false // Plasma2000: authentic crisp Win2000 desktop icon labels",
        )
        # 2. Skip creating a hidden OpenGL effect for every desktop icon. Keep
        # the opacity override for Plasma versions with a different loader.
        src = src.replace(
            """            Component.onCompleted: {
                if (Plasmoid.isContainment && main.GridView.view.isRootView && root.GraphicsInfo.api === GraphicsInfo.OpenGL) {
                    frameLoader.iconShadow = iconShadowComponent.createObject(frameLoader);
                }
            }""",
            "            // Plasma2000: leave frameLoader.iconShadow uninstantiated.",
        )
        src = src.replace(
            "opacity: main.isHidden ? 0.3 : 0.6",
            "opacity: 0.0 // Plasma2000: crisp unblurred Win2000 desktop icons",
        )
        delegate.write_text(src, encoding="utf-8")

    # 3. Default desktop icon size to authentic Win2000 32x32px (iconSize = 1)
    main_xml = dst / "contents" / "config" / "main.xml"
    if main_xml.exists():
        xml_src = main_xml.read_text(encoding="utf-8")
        xml_src = xml_src.replace(
            '<entry name="iconSize" type="Int">\n      <label>The icon size to use for Folder View icons. 0 = 22px (smallMedium); 1 = 32px (medium); 2 = 48px (large); 3 = 64px (huge); 4 = 96px (large * 2); 5 = 128px (enormous); 6 = 256px (enormous * 2)</label>\n      <default>3</default>',
            '<entry name="iconSize" type="Int">\n      <label>The icon size to use for Folder View icons. 0 = 22px (smallMedium); 1 = 32px (medium); 2 = 48px (large); 3 = 64px (huge); 4 = 96px (large * 2); 5 = 128px (enormous); 6 = 256px (enormous * 2)</label>\n      <default>1</default>',
        )
        main_xml.write_text(xml_src, encoding="utf-8")

    return dst
