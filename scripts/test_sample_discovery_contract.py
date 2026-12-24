"""One distributable entry with byte-preserved, separately rendered samples."""

from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from materialize_samples import FIXTURE_NAME, SAMPLE_NAMES, SAMPLES_DIR, materialize_samples


class SampleDiscoveryContractTest(unittest.TestCase):
    def test_only_root_skill_is_discoverable_in_distribution(self):
        root = SAMPLES_DIR.parent
        self.assertEqual(
            sorted(path.relative_to(root).as_posix() for path in root.rglob("SKILL.md")),
            ["SKILL.md"],
        )

    def test_all_four_practice_samples_are_exact_and_independent(self):
        with TemporaryDirectory() as directory:
            out = Path(directory) / "practice"
            paths = materialize_samples(out)
            self.assertEqual(set(paths), set(SAMPLE_NAMES))
            for name, target in paths.items():
                source = SAMPLES_DIR / name
                self.assertFalse((target / FIXTURE_NAME).exists())
                self.assertFalse((source / "SKILL.md").exists())
                expected = {
                    ("SKILL.md" if file.relative_to(source).as_posix() == FIXTURE_NAME
                     else file.relative_to(source).as_posix()): file.read_bytes()
                    for file in source.rglob("*") if file.is_file()
                }
                actual = {
                    file.relative_to(target).as_posix(): file.read_bytes()
                    for file in target.rglob("*") if file.is_file()
                }
                self.assertEqual(actual, expected)

    def test_existing_destination_is_rejected_without_overwrite(self):
        with TemporaryDirectory() as directory:
            out = Path(directory) / "existing"
            out.mkdir()
            marker = out / "keep.txt"
            marker.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                materialize_samples(out)
            self.assertEqual(list(out.iterdir()), [marker])
            self.assertEqual(marker.read_bytes(), b"keep")

    def test_destination_inside_distribution_is_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "samples"
            shutil.copytree(SAMPLES_DIR, source)
            with self.assertRaisesRegex(ValueError, "技能包外"):
                materialize_samples(root / "new", source)
            self.assertFalse((root / "new").exists())

    def test_missing_fixture_does_not_create_destination(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "distribution" / "samples"
            shutil.copytree(SAMPLES_DIR, source)
            (source / "bad-skill" / FIXTURE_NAME).unlink()
            with self.assertRaisesRegex(ValueError, "缺少样例源文件"):
                materialize_samples(root / "new", source)
            self.assertFalse((root / "new").exists())


if __name__ == "__main__":
    unittest.main()
