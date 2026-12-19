"""Regression harness contract; this verifies exit handling, not a scoring model."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from regression_test import run_test
from check_package_references import missing_references
from validate_skill import python_input_calls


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


class PackageReferenceContractTest(TestCase):
    def test_reference_requires_readable_nonblank_text(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            target = root / "references" / "report.md"
            target.parent.mkdir()
            (root / "SKILL.md").write_text("`references/report.md`\n", encoding="utf-8")
            self.assertEqual(missing_references(root), ["references/report.md"])
            cases = [
                (b"", ["references/report.md"]),
                ("\ufeff \n\t".encode("utf-8"), ["references/report.md"]),
                (b"\xff\xfe", ["references/report.md"]),
                ("# 报告\n".encode("utf-8"), []),
            ]
            for payload, expected in cases:
                with self.subTest(payload=payload):
                    target.write_bytes(payload)
                    self.assertEqual(missing_references(root), expected)

    def test_blank_skill_cannot_return_package_pass(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            (root / "SKILL.md").write_text(" \n\t", encoding="utf-8")
            self.assertEqual(missing_references(root), ["SKILL.md"])

    def test_late_invalid_bytes_reject_entire_document(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            skill = root / "SKILL.md"
            target = root / "references" / "report.md"
            target.parent.mkdir()
            skill.write_text("`references/report.md`\n", encoding="utf-8")
            target.write_bytes(b"# Report\n" + b" " * 20000 + b"\xff")
            self.assertEqual(missing_references(root), ["references/report.md"])
            target.write_text("# Report\n", encoding="utf-8")
            skill.write_bytes(skill.read_bytes() + b" " * 20000 + b"\xff")
            self.assertEqual(missing_references(root), ["SKILL.md"])

class InteractiveCallTests(TestCase):
    def test_literal_examples_are_not_execution(self):
        self.assertEqual(python_input_calls('# input()\npattern = "input("'), [])

    def test_real_interactive_calls_remain_detected(self):
        self.assertEqual(python_input_calls('input("prompt")\nbuiltins.input()'), [1, 2])

    def test_invalid_python_is_not_reported_safe(self):
        with self.assertRaises(SyntaxError):
            python_input_calls("if :")
