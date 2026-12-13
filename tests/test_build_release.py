import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


RELEASE_COMMIT = "a7b1fdf53335b5632f186d06ec8eaf78aa40f887"
RELEASE_SHA256 = "dc37b33d62a3779b1866efe20fa9eab10d995262bf737b050d65c706438827eb"
ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_release.py"


class ReleaseBuildTests(unittest.TestCase):
    def test_rebuilds_public_release_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "plugin.zip"
            subprocess.run(
                [sys.executable, BUILDER, RELEASE_COMMIT, output, "--expected-sha256", RELEASE_SHA256],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            self.assertEqual(hashlib.sha256(output.read_bytes()).hexdigest(), RELEASE_SHA256)
            with ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(len(archive.namelist()), 12)
                self.assertIn("astrbot_plugin_little_canary/metadata.yaml", archive.namelist())

    def test_digest_mismatch_leaves_no_artifact(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "plugin.zip"
            result = subprocess.run(
                [sys.executable, BUILDER, RELEASE_COMMIT, output, "--expected-sha256", "0" * 64],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("ZIP digest mismatch", result.stderr)
            self.assertFalse(output.exists())
