# Plasma2000 — Status & Roadmap

## Completed — v0.1.0 (Core Desktop, Chrome & Developer Palettes)
- [x] **Full `Plasma2000` design-token pipeline** (`#3A6EA5` slate-blue desktop, `#D4D0C8` warm putty chrome, `#0A246A → #A6CAF0` active titlebar gradient, `#404040` outer bevel shadow, `#808080 → #C0C0C0` inactive gradient).
- [x] **Taskbar, Start Menu, Quick Launch & Sunken Tray Well** (`org.plasma2000.startmenu`, `org.plasma2000.quicklaunch`, `org.plasma2000.traydivider`) + 32px shadow-free desktop icons (`org.kde.desktopcontainment`).
- [x] **Aurorae v2, Kvantum Qt6, GTK 3/4, Dolphin & Konsole** — 0px/2px caption spacing, smooth 1600px titlebars, opaque 16px 3D scrollbar buttons + dithered tracks, pointed-pentagon sliders, iconless dialog buttons, and 2px sunken viewports.
- [x] **Developer & Browser Cohesion** — Ghostty / Konsole / Alacritty palettes (`NT`, `Paper`, `CMD`), VS Code / Antigravity IDE extension (`Classic` + `Slate Night`), and opt-in Firefox 130+ `userChrome.css`.
- [x] **Workstation Immersion Foundation** — Boot Splash (`Splash.qml`), Lock Screen (`LockScreen.qml`), Alt+Tab `tabbox`, synthesized stereo XDG sound theme, crisp Win2000 cursor pack, and SDDM + Plymouth themes.

## Completed — v0.2.0 (Session Parity, Real Classic Icons & App Packs)
- [x] **Authentic Win2000 Logout & Shut Down Greeter (`scripts/gen_logout.py`)**
  - Full *"Shut Down Plasma 2000"* ComboBox dialog (`Ctrl+Alt+Del` / Leave) with black regular helper text, `Stand by`, and `OK / Cancel`.
  - Authentic compact *"Log Off Plasma 2000"* dialog (Start Menu → **Log Out**, no banner, 32×32 golden key, `Yes / No`).
  - Automatic **Plasma 6.6+ `Plasma/Shell` (`org.kde.plasma.desktop`) override** in `install.sh` (with clean `--uninstall`) so both `ksmserver-logout-greeter` and `kscreenlocker_greet` load Plasma2000 on Plasma 6.6–6.8+.
- [x] **Real Classic Icon Audit (`scripts/gen_icons.py` + `scripts/gen_plasma.py`)**
  - Replaced 23 hand-drawn SVG overrides (Start flag, Control Panel, Online Accounts, all 6 Session/Power icons, Dolphin toolbar actions, System Tray ClipBook/lightbulb/browser/update, and OSD/KRunner/Polkit `-symbolic` aliases) with real multi-size `SE98` / `Redmond97` PNGs (keeping SVGs strictly as fallbacks when classic packs aren't installed), and added `SE98` to `Inherits=`.
  - Unified SDDM, Plymouth, Splash, Lock, and Logout banners around the real `SE98` waving flag emblem and authentic `Plasma 2000 Professional` wordmark typography.
- [x] **Shell Immersion Polish**
  - Tiled 8px `#0A246A` cobalt **segmented OSD progress bars** (`widgets/bar_meter_horizontal.svg` + `LockOsd.qml`).
  - Exact 32×32 regular-weight Win2000 Alt+Tab switcher (`scripts/gen_tabbox.py`), Start Menu search keyboard navigation, and centered floating KRunner (`FreeFloating=true`).
- [x] **Opt-In App Packs & Native Window Frames**
  - `--discord`: `Plasma2000 Classic` & `Plasma2000 Slate Night` themes for Vesktop / Vencord / Equibop / BetterDiscord (`scripts/gen_discord.py`).
  - `--native-frames[=APPS]`: KWin Window Rules forcing native Aurorae Win2000 frames on frameless Electron/CEF apps.
- [x] **Headless Verification (`scripts/verify.py`)** & refreshed `screenshots/` gallery including `session-screens.png`.

## Next / Future Ideas
- [ ] Alternate classic Windows 2000 Appearance token variants (`--variant dark` / *Slate Night*, *Rainy Day*, *Spruce*).
- [ ] Additional opt-in app packs (Obsidian, Thunderbird).
