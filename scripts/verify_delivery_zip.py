"""Compare a delivery ZIP with an independently reviewed staging folder."""

import argparse
from hashlib import sha256
from pathlib import Path
import stat
import sys
from zipfile import BadZipFile, ZipFile
from zlib import error as CompressionError

REQUIRED = ("SKILL.md", "LICENSE")
CHUNK = 64 * 1024
MAX_BYTES = 64 * 1024 * 1024


def name_parts(name):
    parts = name.split("/")
    if (
        any(part in {"", ".", "..", ".git"} for part in parts)
        or "\\" in name or ":" in name or not name.isprintable()
    ):
        raise ValueError(f"不是普通相对文件名：{name!r}")
    return parts


def reviewed_files(folder):
    if not folder.is_dir() or folder.is_symlink():
        raise ValueError("请提供独立审定的普通交付目录")
    files = {}
    total = 0

    def visit(directory):
        nonlocal total
        for path in directory.iterdir():
            name = path.relative_to(folder).as_posix()
            name_parts(name)
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                visit(path)
            elif stat.S_ISREG(info.st_mode):
                total += info.st_size
                if total > MAX_BYTES:
                    raise ValueError("审定目录的文件合计超过 64 MiB")
                files[name] = (info.st_size, path)
            else:
                raise ValueError(f"审定目录含非普通文件：{name}")

    visit(folder)
    for name in REQUIRED:
        if name not in files or files[name][0] == 0:
            raise Hold(f"审定目录缺少非空 {name}")
        if not files[name][1].read_bytes().strip():
            raise Hold(f"审定目录缺少非空 {name}")
    return files


def archive_files(archive, top):
    files = {}
    seen = set()
    for entry in archive.infolist():
        directory = entry.is_dir()
        name = entry.orig_filename[:-1] if directory else entry.orig_filename
        parts = name_parts(name)
        if name in seen:
            raise ValueError(f"ZIP 路径重复：{name}")
        seen.add(name)
        if entry.create_system == 3:
            kind = stat.S_IFMT(entry.external_attr >> 16)
            expected = stat.S_IFDIR if directory else stat.S_IFREG
            if kind not in (0, expected):
                raise ValueError(f"ZIP 包含非普通条目：{name}")
        if top is not None:
            if parts[0] != top or (len(parts) == 1 and not directory):
                raise Hold(f"ZIP 含外层目录 {top} 之外的条目：{name}")
            parts = parts[1:]
        if not directory:
            files["/".join(parts)] = entry
    return files


def same_bytes(left, right):
    for chunk in iter(lambda: left.read(CHUNK), b""):
        if right.read(len(chunk)) != chunk:
            return False
    return not right.read(1)


class Hold(Exception):
    """The candidate cannot be delivered based on the supplied evidence."""


def verify(folder, zip_path, top=None, *, single_skill=False):
    if top is not None and len(name_parts(top)) != 1:
        raise ValueError("--top 必须是一个外层目录名")
    if not zip_path.is_file() or zip_path.is_symlink():
        raise ValueError("请提供普通 ZIP 文件")
    with zip_path.open("rb") as stream:
        stream.seek(0, 2)
        if stream.tell() > MAX_BYTES:
            raise ValueError("ZIP 超过 64 MiB")
        stream.seek(0)
        with ZipFile(stream) as archive:
            files = reviewed_files(folder)
            packed = archive_files(archive, top)
            problems = [f"ZIP 缺文件：{name}" for name in sorted(files.keys() - packed.keys())]
            problems += [f"ZIP 多文件：{name}" for name in sorted(packed.keys() - files.keys())]
            for name in sorted(files.keys() & packed.keys()):
                size, path = files[name]
                entry = packed[name]
                if size == entry.file_size:
                    with path.open("rb") as left, archive.open(entry) as right:
                        if same_bytes(left, right):
                            continue
                problems.append(f"ZIP 文件与审定目录不同：{name}")
            if single_skill:
                # Both sides must agree already. Check both to locate unreviewed
                # entries too; compare basenames conservatively across platforms.
                for name in sorted(files.keys() | packed.keys()):
                    if name != "SKILL.md" and name.rsplit("/", 1)[-1].lower() == "skill.md":
                        problems.append(f"单技能包多出入口：{name}")
            if problems:
                raise Hold("\n".join(problems))
        stream.seek(0)
        digest = sha256()
        for chunk in iter(lambda: stream.read(CHUNK), b""):
            digest.update(chunk)
    return len(files), digest.hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviewed", type=Path, help="独立审定、内容冻结的交付目录")
    parser.add_argument("zip", type=Path, help="拟交付 ZIP")
    parser.add_argument("--top", help="ZIP 若额外套一层目录，填写其准确目录名")
    parser.add_argument("--single-skill", action="store_true", help="另核全包只有根 SKILL.md 入口")
    args = parser.parse_args(argv)
    try:
        count, digest = verify(args.reviewed, args.zip, args.top, single_skill=args.single_skill)
    except Hold as exc:
        print(f"HOLD\n{exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, BadZipFile, CompressionError, EOFError, RuntimeError) as exc:
        print(f"未验证：{exc}", file=sys.stderr)
        return 2
    print(f"文件一致：{count} 个。仅证明相对于审定目录的文件一致性。")
    if args.single_skill:
        print("单技能入口：仅根 SKILL.md")
    print(f"ZIP SHA-256：{digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
