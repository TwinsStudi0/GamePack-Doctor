"""Read-only checks for Unity and Godot project handoffs."""
import argparse
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, BadZipFile


def inspect(entries):
    issues, files, folded = [], {}, {}
    engines = set()

    def report(code, name):
        issues.append({"code": code, "path": name})

    for name, read in entries:
        if name.startswith(("/", "\\")) or ".." in name.split("/") or "\\" in name or re.match(r"^[A-Za-z]:", name):
            report("unsafe_path", name)
            continue
        key = name.casefold()
        if key in folded:
            report("duplicate" if name == folded[key] else "case_collision", name)
            continue
        folded[key] = name
        files[name] = read

    guids = {}
    for name, read in files.items():
        if name.split("/")[-1] == "project.godot":
            engines.add("Godot")
        if ("/" + name).endswith("/ProjectSettings/ProjectVersion.txt"):
            engines.add("Unity")
            root = name[:-len("ProjectSettings/ProjectVersion.txt")]
            if root + "Packages/manifest.json" not in files:
                report("missing_manifest", name)
        if Path(name).name in {".env", "id_rsa", "id_ed25519"}:
            report("private_file_name", name)
        data = read()
        if data.startswith(b"version https://git-lfs.github.com/spec/v1") and b"oid sha256:" in data:
            report("lfs_pointer", name)
        if "/Assets/" in "/" + name and not Path(name).name.startswith("."):
            if not name.endswith(".meta"):
                if name + ".meta" not in files:
                    report("missing_meta", name)
            else:
                match = re.search(rb"(?m)^guid: *([a-fA-F0-9]{32})\s*$", data)
                if match:
                    key = (name.split("Assets/")[0], match[1].lower())
                    if key in guids:
                        report("duplicate_guid", name)
                    guids[key] = name
    return {"engines": sorted(engines), "files": len(files), "issues": issues}


def scan(path):
    if path.is_dir():
        def prefix(p):
            with p.open("rb") as f:
                return f.read(512)

        def entries():
            for p in path.rglob("*"):
                if ".git" not in p.relative_to(path).parts and not p.is_symlink() and p.is_file():
                    yield p.relative_to(path).as_posix(), lambda p=p: prefix(p)
        return inspect(entries())
    with ZipFile(path) as archive:
        def prefix(item):
            with archive.open(item) as f:
                return f.read(512)
        return inspect((i.filename, lambda i=i: prefix(i))
                       for i in archive.infolist() if not i.is_dir())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        result = scan(args.project)
    except (OSError, BadZipFile, RuntimeError, EOFError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result, indent=2))
    sys.exit(int(bool(result["issues"])))
