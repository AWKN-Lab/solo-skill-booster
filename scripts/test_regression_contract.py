"""Regression harness contract; this verifies exit handling, not a scoring model."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from regression_test import run_test
from validate_skill import check_ai_laziness, check_scripts


class RegressionContractTest(TestCase):
    def test_negative_fixture_only_accepts_validator_rejection(self):
        cases = {0: False, 1: True, 2: False, -9: False}
        with TemporaryDirectory() as path:
            for actual, passed in cases.items():
                with self.subTest(actual=actual), patch(
                    "subprocess.run", return_value=subprocess.CompletedProcess([], actual)
                ):
                    result = run_test({"name": "blocked", "path": Path(path), "expected_exit": 1})
                    self.assertEqual(result["passed"], passed)

    def test_timeout_cannot_count_as_expected_rejection(self):
        with TemporaryDirectory() as path, patch(
            "subprocess.run", side_effect=subprocess.TimeoutExpired([], 30)
        ):
            self.assertFalse(
                run_test({"name": "blocked", "path": Path(path), "expected_exit": 1})["passed"]
            )

    def test_literal_description_does_not_fail_same_source_directory(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            md = root / "SKILL.md"
            md.write_text("This describes `input()` without running it.\n", encoding="utf-8")
            scripts = root / "scripts"
            scripts.mkdir()
            program = scripts / "workflow.py"
            program.write_text('message = "input()"\n# input()\n', encoding="utf-8")

            def fails():
                return [f for f in check_scripts(path) + check_ai_laziness(path) if f["status"] == "FAIL"]

            self.assertFalse(fails())
            program.write_text('answer = input("Name: ")\n', encoding="utf-8")
            self.assertEqual([f["check"] for f in fails()], ["脚本交互阻塞"])

    def test_python_example_call_still_blocks_in_same_markdown_file(self):
        with TemporaryDirectory() as path:
            md = Path(path) / "SKILL.md"
            md.write_text('```python\nlabel = "input()"\n```\n', encoding="utf-8")
            self.assertFalse(any(f["status"] == "FAIL" for f in check_ai_laziness(path)))
            md.write_text('```python\nlabel = input("Name: ")\n```\n', encoding="utf-8")
            finding = check_ai_laziness(path)[0]
            self.assertEqual((finding["check"], finding["status"]), ("样例交互阻塞", "FAIL"))
            self.assertIn("第 2 行", finding["detail"])
