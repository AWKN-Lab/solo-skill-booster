#!/usr/bin/env python3
"""Restore offline sample fixtures into a fresh temporary practice folder."""

from pathlib import Path
import shutil
import sys
import tempfile

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"
SAMPLE_NAMES = ("sample-skill", "good-skill", "bad-skill", "tool-skill")
FIXTURE_NAME = "SKILL.fixture.md"


def materialize_samples(destination, source=SAMPLES_DIR):
    """Copy all examples; write only to a new destination, never the installed skill."""
    destination = Path(destination)
    source = Path(source)
    if source.parent.resolve() in (destination.resolve(), *destination.resolve().parents):
        raise ValueError("练习目录必须在技能包外")
    for name in SAMPLE_NAMES:
        original = source / name
        if not (original / FIXTURE_NAME).is_file():
            raise ValueError(f"缺少样例源文件：{name}/{FIXTURE_NAME}")
        if any(original.rglob("SKILL.md")):
            raise ValueError(f"样例源包含会被客户端自动发现的入口：{name}")
    destination.mkdir(parents=True, exist_ok=False)
    paths = {}
    for name in SAMPLE_NAMES:
        target = destination / name
        shutil.copytree(source / name, target)
        (target / FIXTURE_NAME).rename(target / "SKILL.md")
        paths[name] = target
    return paths


def main():
    temp = None
    try:
        temp = Path(tempfile.mkdtemp(prefix="solo-skill-practice-"))
        paths = materialize_samples(temp / "fixtures")
    except (OSError, ValueError) as exc:
        if temp is not None:
            shutil.rmtree(temp, ignore_errors=True)
        print(f"练习样例还原失败：{exc}", file=sys.stderr)
        return 1
    print("离线练习样例（仅供评审，不可导入或执行）：")
    for name, path in paths.items():
        print(f"{name}: {path}")
    print("练习结束后可删除上述临时目录。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
