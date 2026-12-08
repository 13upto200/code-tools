from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SmokeTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT)
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, "-m", "code_tools.cli", *args],
            cwd=ROOT,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def test_cli_lists_tools(self) -> None:
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("python-cli-editor", result.stdout)
        self.assertIn("pycutter", result.stdout)

    def test_code_analyzer_api(self) -> None:
        from code_tools.tools.code_analyzer import CodeAnalyzer

        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "sample.py"
            sample.write_text(
                "import os\n\nclass Demo:\n    def run(self):\n        return os.name\n",
                encoding="utf-8",
            )
            result = CodeAnalyzer().analyze_file(str(sample))
            self.assertEqual(result.language, "python")
            self.assertEqual(len(result.classes), 1)
            self.assertIn("os", result.imports)

    def test_pycutter_dispatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sample = tmp_path / "sample.py"
            out_dir = tmp_path / "out"
            sample.write_text(
                textwrap.dedent(
                    """
                    import os

                    class Demo:
                        def run(self):
                            return os.name
                    """
                ).strip()
                + "\n",
                encoding="utf-8",
            )
            result = self.run_cli("pycutter", str(sample), "--output-dir", str(out_dir), "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((out_dir / "Demo.txt").exists())
            self.assertIn('"total_classes": 1', result.stdout)


if __name__ == "__main__":
    unittest.main()

