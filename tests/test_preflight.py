from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "codex-voice-agent" / "scripts" / "preflight.py"
SKILL = ROOT / "skills" / "codex-voice-agent" / "SKILL.md"


def load_preflight():
    spec = importlib.util.spec_from_file_location("preflight", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load preflight module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PreflightTests(unittest.TestCase):
    def test_json_output_is_valid_and_redacts_secrets(self):
        env = os.environ.copy()
        env["OPENAI_API_KEY"] = "secret-that-must-not-appear"
        completed = subprocess.run(
            (sys.executable, str(SCRIPT), "--json"),
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertNotIn("secret-that-must-not-appear", completed.stdout)
        report = json.loads(completed.stdout)
        self.assertTrue(report["credentials_present"]["OPENAI_API_KEY"])

    def test_strict_mode_rejects_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run(
                (sys.executable, str(SCRIPT), "--repo", directory, "--strict"),
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(completed.returncode, 1)

    def test_repo_detection_accepts_project_name(self):
        module = load_preflight()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "speech-to-speech"\n',
                encoding="utf-8",
            )
            report = module.inspect_repo(root)
        self.assertIsNotNone(report)
        self.assertTrue(report["looks_like_project"])

    def test_skill_frontmatter_and_name(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: codex-voice-agent", text)
        self.assertIn("description:", text)
        self.assertNotIn("TODO", text)


if __name__ == "__main__":
    unittest.main()
