#!/usr/bin/env python3
"""Apply find/replace patches to decoded APK text files (smali, xml, any text)."""
import json
import pathlib
import re
import sys

DECODED = pathlib.Path("work/dec")


def apply_patch(index: int, patch: dict) -> None:
    rel = patch.get("file")
    if not rel:
        raise ValueError(f"patch[{index}] missing 'file'")
    target = DECODED / rel
    if not target.is_file():
        raise FileNotFoundError(f"patch[{index}] target not found: {target}")

    find = patch.get("find")
    replace = patch.get("replace", "")
    if find is None:
        raise ValueError(f"patch[{index}] missing 'find'")

    count_raw = patch.get("count", 1)
    count = 0 if count_raw == "all" else int(count_raw)

    text = target.read_text(encoding="utf-8")

    if patch.get("regex"):
        new_text, hits = re.subn(find, replace, text, count=count)
    else:
        if find in text:
            new_text = text.replace(find, replace, count)
            hits = 1
        else:
            new_text = text
            hits = 0

    if hits == 0:
        raise RuntimeError(f"patch[{index}] find pattern not present in {rel}")

    target.write_text(new_text, encoding="utf-8")
    print(f"ok   patch[{index}] {rel} hits={hits}")


def main() -> int:
    cfg_path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "patches.json")
    if not cfg_path.is_file():
        print(f"patch config missing: {cfg_path}", file=sys.stderr)
        return 2

    patches = json.loads(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(patches, list) or not patches:
        print("patch config must be a non-empty JSON list", file=sys.stderr)
        return 2

    for i, patch in enumerate(patches):
        try:
            apply_patch(i, patch)
        except Exception as exc:
            print(f"FAIL patch[{i}]: {exc}", file=sys.stderr)
            return 3

    print(f"done: {len(patches)} patch(es) applied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
