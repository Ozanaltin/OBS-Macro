"""Offline source checks. No subprocess, OBS installation or keyboard required."""
from pathlib import Path, PureWindowsPath
import re
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / "StartOBS.bat").read_text(encoding="utf-8")


class LauncherTests(unittest.TestCase):
    def test_launch_uses_configured_folder(self):
        commands = re.findall(r"(?im)^ *start .+$", SCRIPT)
        self.assertEqual(len(commands), 1)
        self.assertEqual(len(re.findall(r'(?im)^set "OBS_DIR=', SCRIPT)), 1)
        for folder in (r"X:\Apps\OBS Studio", r"Y:\Tools & Video (64)!\bin"):
            with self.subTest(folder=folder):
                # Expand just the folder placeholder, without interpreting batch code.
                command = commands[0].replace("%OBS_DIR%", folder)
                exe = PureWindowsPath(folder) / "obs64.exe"
                self.assertEqual(command.split(" ||")[0],
                                 f'start "" /D "{folder}" "{exe}" --minimize-to-tray')

    def test_running_and_missing_checks_precede_launch(self):
        before_launch = SCRIPT.split('\nstart ', 1)[0]
        self.assertIn('tasklist /FI "IMAGENAME eq obs64.exe"', before_launch)
        running, separator, missing = before_launch.partition(
            r'if not exist "%OBS_DIR%\obs64.exe" (')
        self.assertTrue(separator, "Missing executable check")
        self.assertRegex(running, r'if not errorlevel 1 \([^)]*exit /b 0\s*\)')
        self.assertRegex(missing, r'^[^)]*exit /b 2\s*\)')

    def test_returns_to_caller(self):
        self.assertNotRegex(SCRIPT, r'(?im)\bexit\b(?! +/b\b)')
        self.assertRegex(SCRIPT, r'(?im)^setlocal .*disabledelayedexpansion')
        self.assertRegex(SCRIPT, r'--minimize-to-tray \|\| exit /b 1\s+exit /b 0\s*$')


if __name__ == "__main__":
    unittest.main()
