"""Exercise the generated desktop override even on machines without Plasma."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from scripts import verify

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gen_desktop_override


class ThemeTests(unittest.TestCase):
    def test_idle_timer(self):
        raw = '''
            // Timer { running: true; repeat: true }
            Item {
                property string example: "Timer { running: true; repeat: true }"
                Timer { running: true && parent.visible; repeat: true }
                Timer { running: parent.visible; repeat: true }
                Timer { running: true; onTriggered: { console.log("}") } repeat: true }
            }
        '''
        self.assertEqual(verify.idle_timer_lines(verify.code_only(raw)), [7])

    def test_desktop_shadow_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "desktop"
            dist = Path(tmp) / "dist"
            delegate = Path("contents/ui/FolderItemDelegate.qml")
            (source / delegate).parent.mkdir(parents=True)
            original = """import QtQuick
Item {
    Component.onCompleted: {
        if (isOpenGL) {
            frameLoader.iconShadow = iconShadowComponent . createObject( frameLoader );
        }
        keepOtherWork();
    }
}
"""
            (source / delegate).write_text(original, encoding="utf-8")
            with patch.object(gen_desktop_override, "SYS_CONTAINMENT", source):
                output = gen_desktop_override.generate_desktop_override({}, dist)
            generated = (output / delegate).read_text(encoding="utf-8")
            self.assertNotIn("createObject", generated)
            self.assertIn("keepOtherWork()", generated)
            with patch.object(verify, "DIST", dist), patch.object(verify, "lint_qml", return_value=[]):
                self.assertEqual(verify.check_runtime_hygiene(), [])
                (output / delegate).write_text(original, encoding="utf-8")
                self.assertIn("icon shadows", "\n".join(verify.check_runtime_hygiene()))

    def test_offscreen_checks_fresh_files_independently_of_logging(self):
        with tempfile.TemporaryDirectory() as tmp:
            capture = Path(tmp) / "capture"
            capture.mkdir()
            old = Path(tmp) / "previous"
            old.mkdir()
            names = ("sddm_login.png", "lockscreen.png", "lock_osd.png",
                     "logout_shutdown.png", "logout_logoff.png", "splash.png")
            for name in names:
                Image.new("RGB", (4, 4)).save(old / name)
            with patch("subprocess.run") as run:
                run.return_value.returncode = 0
                run.return_value.stdout = run.return_value.stderr = ""
                self.assertTrue(verify._render_qml("qml6", capture, old))
                for name in names:
                    Image.new("RGB", (4, 4)).save(capture / name)
                self.assertEqual(verify._render_qml("qml6", capture, old), [])
                (capture / names[0]).write_bytes(b"not a PNG")
                self.assertTrue(verify._render_qml("qml6", capture, old))
