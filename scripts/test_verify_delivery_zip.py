"""Exercise the ZIP command with synthetic, non-executable fixtures."""

from hashlib import sha256
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZIP_DEFLATED, ZipFile

SCRIPT = Path(__file__).with_name("verify_delivery_zip.py")
FIXTURE = {
    "SKILL.md": b"# Fictional Skill\n",
    "LICENSE": b"Fictional licence A\n",
    "samples/example.md": b"Expected result A\n",
}


class DeliveryZipTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "reviewed"
        for name, data in FIXTURE.items():
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.archive = Path(temp.name) / "delivery.zip"

    def zip(self, files, top=""):
        with ZipFile(self.archive, "w", compression=ZIP_DEFLATED) as out:
            for name, data in files.items():
                out.writestr(top + name, data)

    def run_check(self, *options):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.folder), str(self.archive), *options],
            text=True, encoding="utf-8", capture_output=True, check=False,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            timeout=10,
        )

    def test_exact_copy_returns_count_and_actual_zip_digest(self):
        self.zip(FIXTURE)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 个", result.stdout)
        self.assertIn(sha256(self.archive.read_bytes()).hexdigest(), result.stdout)

    def test_declared_top_directory_returns_match(self):
        self.zip(FIXTURE, "solo-skill-booster/")
        self.assertEqual(self.run_check("--top", "solo-skill-booster").returncode, 0)
        self.assertEqual(self.run_check("--top", "wrong").returncode, 1)

    def test_wrapped_zip_with_unreviewed_outer_file_holds(self):
        self.zip(FIXTURE, "solo-skill-booster/")
        with ZipFile(self.archive, "a") as out:
            out.writestr("outer.txt", b"Not in the reviewed folder")
        result = self.run_check("--top", "solo-skill-booster")
        self.assertEqual(result.returncode, 1)
        self.assertIn("外层目录", result.stderr)

    def test_large_equal_size_file_diff_is_not_missed(self):
        name = "samples/example.md"
        # Change only the byte after a complete streaming block.
        head = b"x" * (64 * 1024)
        (self.folder / name).write_bytes(head + b"A")
        self.zip({**FIXTURE, name: head + b"B"})
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("不同：samples/example.md", result.stderr)

    def test_same_fixture_with_old_example_and_license_is_a_false_success(self):
        stale = dict(FIXTURE)
        stale["LICENSE"] = b"Fictional licence B\n"
        stale["samples/example.md"] = b"Expected result B\n"
        self.zip(stale)
        # The existing workflow's ZIP entry-readability check still passes.
        with ZipFile(self.archive) as package:
            self.assertEqual(package.read("SKILL.md"), FIXTURE["SKILL.md"])
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("不同：LICENSE", result.stderr)
        self.assertIn("不同：samples/example.md", result.stderr)
        self.assertNotIn("ZIP SHA-256", result.stdout)

    def test_missing_and_unreviewed_files_are_listed(self):
        candidate = dict(FIXTURE, **{"notes.txt": b"Not reviewed\n"})
        del candidate["LICENSE"]
        self.zip(candidate)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("缺文件：LICENSE", result.stderr)
        self.assertIn("多文件：notes.txt", result.stderr)

    def test_agreement_is_not_enough_when_reviewed_license_is_absent(self):
        (self.folder / "LICENSE").unlink()
        self.zip({name: data for name, data in FIXTURE.items() if name != "LICENSE"})
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("审定目录缺少非空 LICENSE", result.stderr)

    def test_agreement_is_not_enough_with_empty_reviewed_license(self):
        (self.folder / "LICENSE").write_bytes(b"   \n")
        self.zip(dict(FIXTURE, LICENSE=b"   \n"))
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("审定目录缺少非空 LICENSE", result.stderr)

    def test_unreadable_zip_is_not_reported_as_a_mismatch_or_match(self):
        self.archive.write_bytes(b"not a ZIP")
        result = self.run_check()
        self.assertEqual(result.returncode, 2)
        self.assertIn("未验证", result.stderr)
        self.assertEqual(result.stdout, "")

    def add_reviewed(self, name, data=b"# Practice only"):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return {**FIXTURE, name: data}

    def test_matching_nested_skill_is_byte_equal_but_not_single(self):
        name = "samples/other/SKILL.md"
        self.zip(self.add_reviewed(name))
        self.assertEqual(self.run_check().returncode, 0)
        result = self.run_check("--single-skill")
        self.assertEqual(result.returncode, 1)
        self.assertIn(name, result.stderr)
        self.assertNotIn("ZIP SHA-256", result.stdout)

    def test_wrapped_fixtures_and_guides_are_not_skill_entries(self):
        name = "samples/practice/SKILL.fixture.md"
        self.zip(self.add_reviewed(name), top="kit/")
        result = self.run_check("--top", "kit", "--single-skill")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("单技能入口", result.stdout)
        self.assertIn(sha256(self.archive.read_bytes()).hexdigest(), result.stdout)

    def test_case_variant_entry_is_flagged_only_in_single_mode(self):
        name = "examples/skill.MD"
        self.zip(self.add_reviewed(name))
        self.assertEqual(self.run_check().returncode, 0)
        result = self.run_check("--single-skill")
        self.assertEqual(result.returncode, 1)
        self.assertIn(name, result.stderr)

    def test_single_mode_still_checks_bytes_and_required_root(self):
        self.zip(dict(FIXTURE, LICENSE=b"changed"))
        result = self.run_check("--single-skill")
        self.assertEqual(result.returncode, 1)
        self.assertIn("不同：LICENSE", result.stderr)
        (self.folder / "SKILL.md").unlink()
        self.zip({n: b for n, b in FIXTURE.items() if n != "SKILL.md"})
        result = self.run_check("--single-skill")
        self.assertEqual(result.returncode, 1)
        self.assertIn("缺少非空 SKILL.md", result.stderr)


if __name__ == "__main__":
    unittest.main()
