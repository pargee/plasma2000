# Plasma2000 Contributor & Agent Guide

This repository holds the core **Plasma2000** visual theme suite for KDE Plasma 6. All built assets under `dist/` are deterministically generated from [`tokens/plasma2000-light.json`](tokens/plasma2000-light.json) via `python3 scripts/build.py --clean`.

## Architecture & Scope

- **Edit generators, not `dist/`:** Make changes in `tokens/` or `scripts/gen_*.py`, then regenerate `dist/` with `python3 scripts/build.py --clean`.
- **Keep theme assets separate from runtime widgets:** Do not add polling desktop utilities or external API/CLI plasmoids to this repository. Native classic widgets belong in `plasma2000-powertoys`; standalone functional utilities belong in their own repositories.
- **Opt-in app styling:** Keep third-party app styling (Firefox, Discord, VS Code, terminals) and system-level themes (SDDM, Plymouth) opt-in via `install.sh` flags.

## Plasma 6 Runtime & `plasmashell` Hygiene

Taskbar widgets (`scripts/gen_taskbar_widgets.py`) and desktop overrides (`scripts/gen_desktop_override.py`) run inside the long-lived `plasmashell` process. Violations here cause idle CPU wakeups, memory leaks, or a broken taskbar after sleep/resume:

- **No idle `Timer` polling on panels or the taskbar:** Never add an unconditional repeating `Timer` (`running: true` + `repeat: true`) to walk the QML scene graph or poll layout geometry. Use declarative QML bindings (`Instantiator` + `Binding`, geometry bindings) instead.
- **Avoid QML binding loops in model expressions:** When inspecting QML items inside a model expression, use `item.hasOwnProperty("prop")` instead of `"prop" in item` so evaluating the model does not read a property that its delegate mutates.
- **Skip unused GPU/shader allocations:** When disabling Plasma visual effects (such as desktop icon `DropShadow`), prevent calling `createObject(...)` rather than only setting `opacity: 0.0`.
- **Stable `Plasma5Support.DataSource` names:** Never append monotonic counters (`#seq=`, `#s=`, etc.) or per-call payloads to `connectSource(cmd)` strings. `DataSource` retains every unique `sourceName` permanently in a `QQmlPropertyMap` even after `disconnectSource()`. Always guard against overlapping calls and wrap external commands with `timeout`.
- **Gate active-only timers:** Any animation, feedback, or cursor-tracking timer (e.g., KWin hourglass) must only run while actively visible/needed.

## Verification Before Committing

Run the same checks as GitHub Actions. CI installs Qt 6 through
`PySide6-Essentials` and requires `qmllint`. Locally, use the Qt 6 tools
from your distribution or set `QMLLINT` to the path of your Qt 6 executable.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build.py --clean
python3 scripts/verify.py
```
