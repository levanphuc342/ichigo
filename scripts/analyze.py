#!/usr/bin/env python3
"""Recon pass 16: full g41 label tail, all e41.b callers, all resources with lock text."""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
SM = ROOT / "work" / "dec" / "smali"
DEC = ROOT / "work" / "dec"
VI = ROOT / "work" / "dec_vi"

if not (VI / "res" / "values-vi" / "strings.xml").exists():
    subprocess.run(["java", "-jar", "tools/apktool.jar", "d", "-f", "-q",
                    "work/xapk/config.vi.apk", "-o", str(VI)], capture_output=True, text=True)

lines = (SM / "g41.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
print("===== g41.smali lines 2140-2412 =====")
for k in range(2139, len(lines)):
    print(f"{k+1:5}: {lines[k].rstrip()}")

print("\n===== ALL SMALI CALLERS OF e41->b =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "Le41;->b(" in t:
        print("FILE", f.relative_to(SM))
        for i, l in enumerate(t.splitlines(), 1):
            if "Le41;" in l:
                print(f"  {i}: {l.strip()[:200]}")

print("\n===== RESOURCES CONTAINING 'kh\u00f3a' OR 'g\u00f3i' (utf-8) =====")
needles = ["kh\u00f3a", "kho\u00e1", "g\u00f3i", "G\u00f3i", "b\u1ecb kh"]
for base in (DEC, VI):
    res = base / "res"
    if not res.is_dir():
        continue
    for f in sorted(res.rglob("*.xml")):
        if f.stat().st_size > 3_000_000:
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        if any(n in t for n in needles):
            for i, line in enumerate(t.splitlines(), 1):
                if any(n in line for n in needles):
                    print(f"{f.relative_to(ROOT)}:{i}: {line.strip()[:240]}")

print("\n===== BASE STRINGS: names containing model/overlay/locked/limit =====")
for line in (DEC / "res" / "values" / "strings.xml").read_text(encoding="utf-8", errors="ignore").splitlines():
    low = line.lower()
    if "string name" in low and any(k in low for k in ("model", "overlay", "lock", "tier", "limit")):
        print(" ", line.strip()[:240])

print("\n===== ALL SMALI const-string containing lock emoji or ': ' format =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "\\ud83d\\udd12" in t or "\\ud83d\\udd12" in t:
        print("emoji file:", f.relative_to(SM))
