"""Generate a clean-room synthesized Windows 2000-inspired XDG Sound Theme (sounds/Plasma2000).

Uses pure-Python stereo FM/electric-piano synthesis (warm chords, bell chimes, subtle clicks)
encoded to Ogg Vorbis (.oga) via ffmpeg (with WAV fallback if ffmpeg is unavailable).
Zero copyrighted audio samples.
"""

from __future__ import annotations

import math
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

from common import DIST_DIR, ensure_dir, write_text

SR = 44100


def _mix_add(buf_l: list[float], buf_r: list[float], start_s: float, dur_s: float, fn) -> None:
    i0 = int(start_s * SR)
    n = int(dur_s * SR)
    end = min(len(buf_l), i0 + n)
    for i in range(max(0, i0), end):
        t = (i - i0) / SR
        vl, vr = fn(t, dur_s)
        buf_l[i] += vl
        buf_r[i] += vr


def _epiano_note(freq: float, amp: float = 0.22, pan: float = 0.0, bright: float = 1.6):
    """Warm late-90s workstation electric piano / FM pad voice."""
    gl = math.sqrt(0.5 * (1.0 - pan))
    gr = math.sqrt(0.5 * (1.0 + pan))
    w1 = 2.0 * math.pi * freq

    def sample(t: float, dur: float) -> tuple[float, float]:
        atk = min(1.0, t / 0.012)
        dec = math.exp(-t * (2.6 / max(0.25, dur)))
        rel = min(1.0, max(0.0, (dur - t) / 0.08))
        env = atk * dec * rel
        # Gentle FM bell tine transient + warm fundamental + 2nd/3rd harmonics
        mod = bright * math.exp(-t * 9.0) * math.sin(2.0 * w1 * t)
        val = (
            0.72 * math.sin(w1 * t + mod)
            + 0.20 * math.sin(2.0 * w1 * t) * math.exp(-t * 3.5)
            + 0.08 * math.sin(3.0 * w1 * t) * math.exp(-t * 7.0)
        ) * amp * env
        return val * gl, val * gr

    return sample


def _bell_tone(freq: float, amp: float = 0.25, pan: float = 0.0):
    """Crisp bright crystalline bell chime."""
    gl = math.sqrt(0.5 * (1.0 - pan))
    gr = math.sqrt(0.5 * (1.0 + pan))
    w = 2.0 * math.pi * freq

    def sample(t: float, dur: float) -> tuple[float, float]:
        atk = min(1.0, t / 0.004)
        env = atk * math.exp(-t * (6.5 / max(0.15, dur))) * min(1.0, max(0.0, (dur - t) / 0.04))
        val = (
            0.68 * math.sin(w * t)
            + 0.22 * math.sin(2.756 * w * t) * math.exp(-t * 14.0)
            + 0.10 * math.sin(4.0 * w * t) * math.exp(-t * 18.0)
        ) * amp * env
        return val * gl, val * gr

    return sample


def _render_clip(total_s: float, events: list[tuple[float, float, Any]]) -> tuple[list[float], list[float]]:
    n = int(total_s * SR)
    bl = [0.0] * n
    br = [0.0] * n
    for start_s, dur_s, fn in events:
        _mix_add(bl, br, start_s, dur_s, fn)
    # Soft peak normalization to -1.5 dBFS
    peak = max((max(abs(x), abs(y)) for x, y in zip(bl, br)), default=0.0)
    if peak > 0.84:
        gain = 0.84 / peak
        bl = [x * gain for x in bl]
        br = [y * gain for y in br]
    return bl, br


def _write_sound(stereo_dir: Path, name: str, bl: list[float], br: list[float], has_ffmpeg: bool) -> Path:
    pcm = bytearray()
    for l, r in zip(bl, br):
        il = max(-32767, min(32767, int(l * 32767.0)))
        ir = max(-32767, min(32767, int(r * 32767.0)))
        pcm += struct.pack("<hh", il, ir)

    if has_ffmpeg:
        out_path = stereo_dir / f"{name}.oga"
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_wav = Path(tmp.name)
        try:
            with wave.open(str(tmp_wav), "wb") as wf:
                wf.setnchannels(2)
                wf.setsampwidth(2)
                wf.setframerate(SR)
                wf.writeframes(pcm)
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_wav), "-c:a", "libvorbis", "-q:a", "4", str(out_path)],
                check=True,
            )
        finally:
            tmp_wav.unlink(missing_ok=True)
        return out_path

    out_path = stereo_dir / f"{name}.wav"
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm)
    return out_path


def _noise_rustle(dur_s: float = 0.24) -> tuple[list[float], list[float]]:
    """Gentle filtered crisp paper-rustle sound for emptying Trash."""
    n = int(dur_s * SR)
    bl, br = [0.0] * n, [0.0] * n
    seed = 20000217
    prev_l = 0.0
    prev_r = 0.0
    for i in range(n):
        t = i / SR
        # Deterministic LCG noise
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        r1 = ((seed >> 8) / 0xFFFFFF) * 2.0 - 1.0
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        r2 = ((seed >> 8) / 0xFFFFFF) * 2.0 - 1.0
        # Simple high-pass difference for paper crispness
        hp_l = r1 - 0.65 * prev_l
        hp_r = r2 - 0.65 * prev_r
        prev_l, prev_r = r1, r2
        env = math.sin(math.pi * min(1.0, t / dur_s)) ** 1.4 * (0.6 + 0.4 * math.sin(2.0 * math.pi * 16.0 * t) ** 2)
        bl[i] = hp_l * env * 0.16
        br[i] = hp_r * env * 0.16
    return bl, br


def generate_sounds(tokens: dict[str, Any], out_root: Path = DIST_DIR) -> Path:
    meta = tokens["meta"]
    theme_dir = ensure_dir(out_root / "sounds" / meta["id"])
    stereo_dir = ensure_dir(theme_dir / "stereo")
    has_ffmpeg = shutil.which("ffmpeg") is not None

    index_theme = (
        "[Sound Theme]\n"
        f"Name={meta['displayName']}\n"
        "Comment=Clean-room synthesized Windows 2000 workstation chimes and chords\n"
        "Inherits=ocean,freedesktop\n"
        "Directories=stereo\n"
        "Example=theme-demo\n\n"
        "[stereo]\n"
        "OutputProfile=stereo\n"
    )
    write_text(theme_dir / "index.theme", index_theme)

    # Musical note frequencies (Hz)
    # 1. Warm lush major-9th workstation startup chord (Db-F-Ab-C-Eb vibe in Eb major9)
    startup_clip = _render_clip(
        2.35,
        [
            (0.00, 1.95, _epiano_note(311.13, 0.24, -0.35, 1.4)),  # Eb4
            (0.08, 1.95, _epiano_note(466.16, 0.22, 0.25, 1.5)),   # Bb4
            (0.18, 1.85, _epiano_note(587.33, 0.20, -0.15, 1.8)),  # D5
            (0.30, 1.90, _epiano_note(622.25, 0.24, 0.30, 1.9)),   # Eb5
            (0.42, 1.80, _epiano_note(783.99, 0.18, -0.25, 2.0)),  # G5
            (0.42, 1.75, _epiano_note(155.56, 0.20, 0.00, 0.6)),   # Eb3 warm bass
        ],
    )

    # 2. Gentle warm descending logout cadence
    logout_clip = _render_clip(
        1.55,
        [
            (0.00, 0.90, _epiano_note(622.25, 0.20, 0.25, 1.5)),   # Eb5
            (0.16, 0.95, _epiano_note(466.16, 0.20, -0.20, 1.3)),  # Bb4
            (0.34, 1.15, _epiano_note(392.00, 0.18, 0.10, 1.1)),   # G4
            (0.52, 1.00, _epiano_note(311.13, 0.22, 0.00, 0.9)),   # Eb4
        ],
    )

    # 3. Classic workstation error chord (low resolute double-note)
    error_clip = _render_clip(
        0.55,
        [
            (0.00, 0.45, _epiano_note(220.00, 0.28, -0.15, 1.1)),  # A3
            (0.00, 0.45, _epiano_note(261.63, 0.24, 0.15, 1.0)),   # C4
            (0.02, 0.42, _epiano_note(164.81, 0.22, 0.00, 0.8)),   # E3
        ],
    )

    # 4. Classic exclamation / warning 2-note chime
    warn_clip = _render_clip(
        0.55,
        [
            (0.00, 0.30, _bell_tone(659.25, 0.22, -0.15)),  # E5
            (0.09, 0.40, _bell_tone(523.25, 0.24, 0.15)),   # C5
        ],
    )

    # 5. Crisp information / notification bell ding
    ding_clip = _render_clip(
        0.60,
        [
            (0.00, 0.55, _bell_tone(880.00, 0.22, -0.10)),  # A5
            (0.00, 0.50, _epiano_note(440.00, 0.16, 0.10, 1.2)),
        ],
    )

    # 6. Rising 2-note device connect / falling 2-note device disconnect
    dev_add_clip = _render_clip(
        0.42,
        [
            (0.00, 0.22, _bell_tone(523.25, 0.20, -0.15)),
            (0.10, 0.28, _bell_tone(783.99, 0.22, 0.15)),
        ],
    )
    dev_rem_clip = _render_clip(
        0.42,
        [
            (0.00, 0.22, _bell_tone(783.99, 0.20, 0.15)),
            (0.10, 0.28, _bell_tone(523.25, 0.22, -0.15)),
        ],
    )

    # 7. Subtle crisp volume-change feedback pip
    vol_clip = _render_clip(
        0.11,
        [
            (0.00, 0.09, _bell_tone(740.00, 0.18, 0.0)),
        ],
    )

    # 8. Gentle 3-note battery caution
    batt_clip = _render_clip(
        0.65,
        [
            (0.00, 0.20, _bell_tone(587.33, 0.20, 0.0)),
            (0.16, 0.20, _bell_tone(587.33, 0.20, 0.0)),
            (0.32, 0.28, _bell_tone(440.00, 0.22, 0.0)),
        ],
    )

    trash_clip = _noise_rustle(0.24)

    # Write primary sound files + alias symlinks for full KDE Plasma 6 event coverage
    primaries = {
        "desktop-login": startup_clip,
        "desktop-logout": logout_clip,
        "dialog-error": error_clip,
        "dialog-warning": warn_clip,
        "dialog-information": ding_clip,
        "device-added": dev_add_clip,
        "device-removed": dev_rem_clip,
        "audio-volume-change": vol_clip,
        "battery-low": batt_clip,
        "trash-empty": trash_clip,
    }
    ext = ".oga" if has_ffmpeg else ".wav"
    for name, (bl, br) in primaries.items():
        _write_sound(stereo_dir, name, bl, br, has_ffmpeg)

    aliases = {
        "theme-demo": "desktop-login",
        "service-login": "desktop-login",
        "service-logout": "desktop-logout",
        "dialog-error-critical": "dialog-error",
        "dialog-error-serious": "dialog-error",
        "dialog-question": "dialog-warning",
        "outcome-failure": "dialog-error",
        "completion-fail": "dialog-error",
        "bell": "dialog-information",
        "bell-window-system": "dialog-information",
        "message-new-instant": "dialog-information",
        "outcome-success": "dialog-information",
        "completion-success": "dialog-information",
        "battery-caution": "battery-low",
    }
    for alias, target in aliases.items():
        link = stereo_dir / f"{alias}{ext}"
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(f"{target}{ext}")

    return theme_dir
