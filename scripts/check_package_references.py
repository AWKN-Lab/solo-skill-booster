"""Check explicit package references in SKILL.md without running the skill."""
import re
import sys
from pathlib import Path

REFERENCE = re.compile(r"`((?:references|scripts|templates)/[a-zA-Z0-9_./-]+\.[a-zA-Z0-9]+)`")

def read_content(path, root):
    """Explicit references are text files; empty or unreadable files fail closed."""
    try:
        if not path.is_file() or not path.resolve().is_relative_to(root):
            return None
        content = path.read_text(encoding="utf-8-sig")
        return content if content.strip() else None
    except (OSError, UnicodeError, RuntimeError):
        return None


def missing_references(root):
    root = Path(root).resolve()
    skill = root / "SKILL.md"
    content = read_content(skill, root)
    if content is None:
        return ["SKILL.md"]
    paths = sorted(set(REFERENCE.findall(content)))
    return [name for name in paths if ".." in Path(name).parts
            or read_content(root / name, root) is None]

def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    missing = missing_references(root)
    for item in missing:
        print(f"UNAVAILABLE {item} (missing, empty, unreadable, or outside the package)")
    if not missing:
        print("OK: explicit SKILL.md package references")
    return int(bool(missing))

if __name__ == "__main__":
    raise SystemExit(main())
