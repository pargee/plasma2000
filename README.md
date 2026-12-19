# Plasma2000

A pixel-accurate, token-driven **Windows 2000 Professional** theme suite for **KDE Plasma 6**, built for crisp 1:1 rendering on modern Wayland/4K desktops while preserving everyday developer ergonomics.

![Plasma2000 Desktop Showcase](screenshots/desktop-showcase.png)

## Highlights

- **Authentic Windows 2000 Chrome & Palette:** 0px corners, crisp 2px 3D bevels (`#FFFFFF` / `#ECE9E2` / `#808080` / `#404040`), warm putty `#D4D0C8` surfaces, `#3A6EA5` slate-blue desktop, smooth `#0A246A → #A6CAF0` active titlebar gradients, `#808080 → #C0C0C0` inactive gradients, `#FFFFE1` tooltips, and exact `0px`/`2px` Win2000 caption button spacing (`_□` paired, `×` offset).
- **Classic Taskbar, Start Menu, Quick Launch & Sunken Tray Well:**
  - `org.plasma2000.startmenu`: Raised/sunken Start button (upright 4-color waving flag + bold `Start` + 1px dotted focus rect when open), vertical `#0A246A → #3A6EA5` **"Plasma 2000"** side banner, instant search, cascading categories, and 5 Win2000 session power buttons.
  - `org.plasma2000.quicklaunch`: Framed by 2px etched separators and 3px raised rebar handles, with native **Show Desktop** first + flat-until-hover 1px bevel icons.
  - `org.plasma2000.traydivider`: Wraps Plasma's System Tray and 9pt Digital Clock inside one continuous **1px sunken inset tray well** (`#808080` top/left, `#FFFFFF` bottom/right), paired with 16×16 full-color Win2000 tray icons and a compact raised mini-bevel expander.
- **Complete Qt6 (Kvantum), GTK 3/4, Dolphin, Konsole & Firefox Cohesion:**
  - Opaque 16×16 raised 3D scrollbar arrow buttons + tiled 2×2 checkerboard dither tracks, pointed-pentagon sliders, 3-diagonal-dot resize grips, iconless dialog pushbuttons (`Yes`/`No`/`Cancel`), and 2px sunken viewport bevels for Dolphin and Konsole.
  - Squared Windows 2000 property-sheet tabs, sunken URL bar, and beveled popups for **Firefox 130+**.
- **Workstation Immersion Pack:**
  - KWin Alt+Tab `tabbox` (`kwin/tabbox/plasma2000`), QML Boot Splash (`Splash.qml`), Win2000 **Unlock Computer** Lock Screen (`LockScreen.qml` + segmented `LockOsd.qml`), Win2000 **Shut Down / Log Off** Logout Screen (`Logout.qml` + Plasma 6.6+ shell override), segmented cobalt OSD progress meters, floating KRunner (`FreeFloating=true`), synthesized stereo workstation XDG sound theme (`.oga` via `ffmpeg` or `.wav` fallback), crisp Win2000 cursor set, plus optional **SDDM** login & **Plymouth** boot themes.
- **Opt-In App Packs & Modern Developer Palettes:**
  - `Plasma2000-NT`, `Plasma2000-Paper`, and `Plasma2000-CMD` palettes for **Ghostty**, **Konsole**, and **Alacritty**, plus `Plasma2000 Slate Night` & `Plasma2000 Classic` themes for **VS Code / Antigravity IDE**.
  - Opt-in `--firefox` (`userChrome.css`), `--discord` (**Classic** + **Slate Night** for Vesktop/Vencord/Equibop/BetterDiscord), and `--native-frames` KWin window rules for frameless Electron/CEF apps.
- **100% Deterministic Build Pipeline:** Every SVG, color scheme, widget, sound file, cursor, and 4K wallpaper is generated cleanly from [`tokens/plasma2000-light.json`](tokens/plasma2000-light.json) via `scripts/build.py`.

![Start Menu, Sunken System Tray, Volume OSD & Notification](screenshots/start-menu-and-tray.png)

![Log On (SDDM), Unlock Computer, Shut Down & Log Off Windows 2000 Dialogs](screenshots/session-screens.png)

![Unlock Computer Dialog & Firefox Windows 2000 Chrome](screenshots/lock-and-firefox.png)

---

## Quick Start

### 1. Prerequisites

Install **Kvantum**, **Liberation fonts**, and Python 3 with Pillow + NumPy (plus optional `ffmpeg` to encode `.oga` Vorbis sounds instead of `.wav`):

```bash
# Arch / CachyOS / EndeavourOS
sudo pacman -S kvantum ttf-liberation python-pillow python-numpy ffmpeg

# Fedora
sudo dnf install kvantum liberation-sans-fonts liberation-mono-fonts python3-pillow python3-numpy ffmpeg

# Ubuntu / Debian / KDE Neon
sudo apt install qt6-style-kvantum fonts-liberation python3-pil python3-numpy ffmpeg
```

> **Optional (recommended for complete Win2000 folder & system icons):**
> `Plasma2000` automatically pulls authentic multi-size classic icons from [`ClassicOS2000`](https://store.kde.org/), [`Redmond97`](https://github.com/matthewmx86/Redmond97) (`WinClassic_icons`), and [`SE98`](https://github.com/grassmunk/Chicago95) if installed in `~/.local/share/icons/`, and gracefully falls back to built-in SVGs + Breeze/Adwaita when absent.

### 2. Build, Install & Apply

```bash
git clone https://github.com/pargee/plasma2000.git
cd plasma2000

# Build from design tokens, install user-local components, apply theme & reload Plasma
./install.sh --apply --restart-shell

# Or include the classic docked bottom Win2000 taskbar layout + Firefox userChrome.css
./install.sh --apply-layout --firefox --restart-shell

# Optional: also force native Plasma2000 KWin frames onto frameless Electron/CEF apps (Discord, Spotify, Slack)
./install.sh --apply --native-frames --restart-shell
# Or pick specific app window classes:
./install.sh --apply --native-frames=discord,spotify --restart-shell
```

On Plasma 6 Wayland, `--apply` replaces the bouncing launch icon with a pixel-art recreation of the small black-and-white **Working in Background** hourglass beside the pointer. It disappears when the app finishes starting or after five seconds. Apps that skip launch notifications won’t show it. Taskbar feedback and app-controlled cursors keep their existing behavior.

To update just the launch indicator on an existing Plasma2000 installation, run the following from the project directory.

```bash
python3 scripts/build.py
bash scripts/install_hourglass.sh apply
```

Run `bash scripts/install_hourglass.sh remove` to restore the previous launch feedback without removing the theme.

### 3. Optional System-Wide SDDM & Plymouth Themes

```bash
sudo ./install.sh --system --skip-build
```

Then select **Plasma2000** in *System Settings → Colors & Themes → Login Screen (SDDM)*, and activate the Plymouth theme with `sudo plymouth-set-default-theme -R plasma2000` (if Plymouth is enabled on your distro).

### 4. Terminal & IDE Themes

`./install.sh` automatically copies the companion terminal palettes (`Plasma2000-NT`, `Plasma2000-Paper`, `Plasma2000-CMD`) and IDE extension. Enable them in each app:

- **Ghostty:** Add `config-file = plasma2000.conf` to `~/.config/ghostty/config.ghostty` (enables the server-side Win2000 titlebar and `Plasma2000-NT`).
- **Alacritty:** Add under `[general]` in `~/.config/alacritty/alacritty.toml`:
  ```toml
  import = ["~/.config/alacritty/themes/Plasma2000-NT.toml"]
  ```
- **Konsole:** Select `Plasma2000-NT`, `Plasma2000-Paper`, or `Plasma2000-CMD` in *Settings → Edit Current Profile → Appearance*.
- **VS Code / Antigravity IDE:** Pick `Plasma2000 Classic` or `Plasma2000 Slate Night` via *Preferences → Theme → Color Theme* (`install.sh` also switches `window.titleBarStyle` to `native` when an existing `settings.json` is detected).
- **Steam (Recommended Companion):** For a retro early-2000s Steam client look without fighting Valve's hashed CEF classes, install [Millennium](https://steambrew.app/) and add [OldSteam](https://steambrew.app/theme/8YTvx3fAAfwQSu6MNOfH) (`8YTvx3fAAfwQSu6MNOfH`) via *Millennium → Themes → Install a Theme*.

### 5. Uninstall

```bash
./install.sh --uninstall
```

This removes all user-local Plasma2000 files (including `~/.config/gtk-3.0/gtk.css` and `~/.config/gtk-4.0/gtk.css`). Afterward, re-select **Breeze** (or your preferred theme) in *System Settings → Colors & Themes*. If you used `--firefox` or `--system`, remove `<profile>/chrome/userChrome.css` (and the `// Plasma2000` block in `user.js`) or `/usr/share/sddm/themes/Plasma2000` and `/usr/share/plymouth/themes/plasma2000` manually.

---

## CLI Options (`./install.sh`)

| Flag | Description |
|---|---|
| `--apply` | Build, install, and apply colors, Aurorae, Kvantum, Plasma style, icons, cursors, launch hourglass, fonts, GTK 3/4, Dolphin/Konsole inset chrome, Alt+Tab, Splash, Lock Screen wallpaper, and sounds |
| `--apply-layout` | Same as `--apply`, plus applies the classic docked Win2000 taskbar layout (`Start`, `Quick Launch`, `Task Manager`, `Sunken Tray + Clock`) |
| `--restart-shell` | Cleanly restarts `plasma-plasmashell.service` so updated panel widgets, tray well, and icons reload immediately |
| `--firefox` | Installs `userChrome.css` and enables native titlebars (`browser.tabs.inTitlebar = 0`) in detected Firefox profiles |
| `--discord` | Installs `Plasma2000-Classic.theme.css` and `Plasma2000-SlateNight.theme.css` into detected Vesktop / Vencord / Equibop / BetterDiscord `themes/` directories |
| `--native-frames[=APPS]` | Adds KWin Window Rules (`~/.config/kwinrulesrc`) forcing native Plasma2000 frames on frameless Electron/CEF apps (default: `discord,spotify,slack`; preserves existing user rules and removes cleanly on `--uninstall`) |
| `--system` | Installs SDDM login theme (`/usr/share/sddm/themes/Plasma2000`) and Plymouth boot splash (`/usr/share/plymouth/themes/plasma2000`) *(requires `sudo`)* |
| `--skip-build` | Installs from existing `dist/` without re-running `scripts/build.py` |
| `--uninstall` | Cleanly removes all locally installed Plasma2000 files |

---

## Project Architecture

```text
tokens/
  plasma2000-light.json      # Single source of truth for all colors & metrics
scripts/
  build.py                   # Master build orchestrator -> dist/
  gen_colors.py              # KDE color scheme
  gen_aurorae.py             # Aurorae v2 window decorations (0px/2px buttons, 1600px smooth gradients)
  gen_plasma.py              # Plasma 6 desktoptheme SVGs + tray icon overrides
  gen_startmenu.py           # org.plasma2000.startmenu QML plasmoid
  gen_taskbar_widgets.py     # org.plasma2000.quicklaunch + org.plasma2000.traydivider (sunken tray well)
  gen_desktop_override.py    # Shadow-free 32px desktop icon containment override
  gen_icons.py               # Surgical 16-bit Win2000 icon overlay (Start, tray, Dolphin, Konsole, Control Panel)
  gen_cursors.py             # Crisp Win2000 cursor pack
  gen_hourglass.py           # KWin launch indicator with a small monochrome hourglass
  gen_kvantum.py             # Kvantum Qt6 theme + Dolphin & Konsole 2px sunken viewport QSS
  gen_gtk.py                 # Squared 3D beveled GTK 3 & GTK 4 CSS
  gen_firefox.py             # Firefox 130+ Win2000 userChrome.css pack
  gen_discord.py             # Vesktop / Vencord / BetterDiscord Classic + Slate Night .theme.css pack
  gen_terminals.py           # Ghostty, Konsole & Alacritty palettes
  gen_vscode.py              # VS Code / Antigravity IDE color theme extension
  gen_wallpapers.py          # 4K procedural Win2000 wallpapers
  gen_tabbox.py              # Classic KWin Alt+Tab icon switcher
  gen_splash.py              # QML Workstation Boot Splash
  gen_lockscreen.py          # QML "Unlock Computer" Lock Screen & LockOsd
  gen_logout.py              # QML "Shut Down" & compact "Log Off" Logout Screen dialogs
  gen_sounds.py              # Synthesized stereo workstation sound pack (.oga via ffmpeg / .wav fallback)
  gen_boot_login.py          # SDDM Login Theme + Plymouth Boot Splash
  gen_lookandfeel.py         # Plasma 6 Global Theme & layout bundle
  verify.py                  # Headless JSON/QML/icon check + offscreen Qt6 QML render verifier
install.sh                   # End-to-end installer, applier & uninstaller
```

## Customizing

All colors and chrome metrics live in [`tokens/plasma2000-light.json`](tokens/plasma2000-light.json). Edit any value and rebuild/re-apply the full suite with:

```bash
./install.sh --apply --restart-shell
```

## Companion Widgets & Utilities

Standalone Plasma 6 widgets and utilities built to match the Plasma2000 aesthetic:

- **[plasma2000-ai-quota](https://github.com/pargee/plasma2000-ai-quota)** — Windows 2000 System Monitor-styled desktop & taskbar widget tracking ongoing **Antigravity (`agy`)**, **Codex (`codex`)**, and **Claude Code (`claude`)** usage limits, pace ratios, burn rates, and ETAs.
- **[plasma2000-winamp](https://github.com/pargee/plasma2000-winamp)** — Classic Winamp 2.95 desktop & taskbar WindowShade widget with native **MPRIS2** controls (built for **[Sidra](https://github.com/wimpysworld/sidra)** Apple Music, Firefox, Spotify, VLC), live 19-band **PipeWire FFT spectrum analyzer**, Playlist queue (`PL`), and Apple Music Media Library (`ML`) with Album Cover Grid.
- **[plasma2000-powertoys](https://github.com/pargee/plasma2000-powertoys)** — Native Windows 2000 desk-accessory widget pack with selective install (`--only`): **System Monitor** (CPU/GPU/RAM/VRAM/LAN), **Markdown Notepad**, **Local Dev Ports**, **Retro Weather** (Open-Meteo), **Workstation Timer / Pomodoro**, and **ClipBook Viewer** (Klipper clipboard history & pinned snippets).

## Support

Like this project? [Toss me a tip over at Ko-fi](https://ko-fi.com/pargee) — any support is appreciated! ☕

## License

Licensed under **GPL-3.0-or-later** — see [LICENSE](LICENSE) for details.
