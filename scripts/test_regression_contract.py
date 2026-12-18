"""Regression harness contract; this verifies exit handling, not a scoring model."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from regression_test import run_test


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
