"""Check explicit package references in SKILL.md without running the skill."""
import re
import sys
from pathlib import Path

REFERENCE = re.compile(r"`((?:references|scripts|templates)/[a-zA-Z0-9_./-]+\.[a-zA-Z0-9]+)`")

def missing_references(root):
    root = Path(root).resolve()
    skill = root / "SKILL.md"
    if not skill.is_file():
        return ["SKILL.md"]
    paths = sorted(set(REFERENCE.findall(skill.read_text(encoding="utf-8"))))
    return [name for name in paths if ".." in Path(name).parts
            or not (root / name).is_file() or not (root / name).resolve().is_relative_to(root)]

def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    missing = missing_references(root)
    for item in missing:
        print(f"MISSING {item}")
    if not missing:
        print("OK: explicit SKILL.md package references")
    return int(bool(missing))

if __name__ == "__main__":
    raise SystemExit(main())
