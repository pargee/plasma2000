# Plasma2000 — Status & Roadmap

## Completed — Phase 1 & 2 (Core Desktop, Icons, Menus & Apps)
- [x] **Full `Plasma2000` design-token pipeline** (`#3A6EA5` slate-blue desktop, `#D4D0C8` warm putty chrome, `#0A246A → #A6CAF0` active titlebar gradient, `#404040` outer bevel shadow, `#808080 → #C0C0C0` inactive gradient)
- [x] **Smooth high-color Windows 2000 icons + 32px shadow-free desktop icons**
  - Layered `Plasma2000` overlay over `ClassicOS2000` and `Redmond97` with built-in fallbacks.
  - User-local `org.kde.desktopcontainment` override disables blurred DropShadows and defaults desktop icons to classic `32×32px` (`iconSize=1`), with `My Computer`, `My Documents`, and `Recycle Bin` shortcuts.
  - Full-color Win2000 pixel-art icons across Dolphin, Konsole, System Settings (`Online Accounts`, `Night Light`, crisp black `▸` sidebar arrows), and System Tray (`klipper`, brightness sun, browser globe, update badge, raised mini-bevel expander).
- [x] **Pixel-aligned Taskbar, Start Menu, Quick Launch & Sunken Tray Well**
  - Flush non-floating taskbar with raised/sunken Start button (upright 4-color Win2000 flag, bold `Start`, 1px dotted focus rect when open).
  - `org.plasma2000.quicklaunch` with double rebar handles, native **Show Desktop** first, and flat-until-hover 1px bevel icons.
  - `org.plasma2000.traydivider` drawing a continuous **1px sunken inset tray well** around both System Tray (tight `iconSpacing=0`, `scaleIconsToFit=false`) and 9pt Liberation Sans Digital Clock.
- [x] **Aurorae, Kvantum, Dolphin, Konsole, Dialogs & Popups Polish**
  - Aurorae `0px` Minimize/Maximize gap + `2px` Close offset (`ButtonWidthClose=22`) and `1600px` smooth gradient slices eliminating wide-window vertical banding.
  - Opaque 16×16 raised 3D putty scrollbar arrow buttons (`sbarrow-*`) + tiled 16×16 checkerboard dither tracks (fixing both Kirigami/System Settings and Konsole scrollbars).
  - Pointed-pentagon Win2000 sliders, 3-diagonal-dot `[SizeGrip]`, flat putty `[Splitter]`, iconless dialog buttons (`Yes`/`No`/`Cancel`), and 2px sunken 3D viewport frames for Dolphin and Konsole.
  - Sunken circular `radiobutton.svg`, mechanical rocker `switch.svg`, beveled `plasmoidheading.svg`, and Win2000 Volume OSD / notification chrome.
- [x] **Modern developer palettes inside classic Win2000 framing**
  - Ghostty / Konsole / Alacritty (`Plasma2000-NT`, `Plasma2000-Paper`, `Plasma2000-CMD`), VS Code / Antigravity IDE (`Plasma2000 Slate Night` & `Plasma2000 Classic` with single native titlebar), and Firefox 130+ Win2000 property-sheet tabs + sunken URL bar.

## Completed — Phase 3 & 4 (Switcher, Splash, Lock Screen, Sounds & GitHub Release Prep)
- [x] **QML Boot Splash (`contents/splash/Splash.qml`)** & **QML "Unlock Computer" Lock Screen (`contents/lockscreen/LockScreen.qml`)** + `#3A6EA5` live lockscreen wallpaper wiring.
- [x] **KWin Alt+Tab `tabbox` (`kwin/tabbox/plasma2000`)** — classic raised 2px beveled icon switcher.
- [x] **XDG Sound Theme (`sounds/Plasma2000`)** — pure-Python synthesized stereo Ogg Vorbis workstation audio pack.
- [x] **SDDM Login Theme & Plymouth Boot Splash** — Qt6-compatible `Main.qml` (no unused `SddmComponents` import) with optional root install via `sudo ./install.sh --system --skip-build`.
- [x] **GitHub Release Readiness** — GPL-3.0 `LICENSE`, clean `screenshots/` showcase gallery, cross-distro `README.md`, zero hardcoded user paths, and clean initial git history.
