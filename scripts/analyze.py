#!/usr/bin/env python3
"""Recon pass 17: m41.k label builder + all resource strings with locked/tier."""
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

m41 = (SM / "m41.smali").read_text(encoding="utf-8", errors="ignore")
idx = m41.find(".method public final k(")
print("m41.k idx:", idx)
if idx >= 0:
    end = m41.find(".end method", idx)
    print(m41[idx:end + 11])

print("\n===== ALL FREQ TEXT IN XML: lock/locked/tier/goi/khoa =====")
for base in (DEC, VI):
    for f in sorted((base / "res").rglob("*.xml")):
        if f.stat().st_size > 3_000_000:
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        for i, line in enumerate(t.splitlines(), 1):
            low = line.lower()
            if any(k in low for k in ("locked", "lock", "kh\u00f3a", "kho\u00e1", "tier")) and "<string" in low:
                print(f"{f.relative_to(ROOT)}:{i}: {line.strip()[:220]}")

print("\n===== SMALI const-string containing 'Locked' / 'kh\u00f3a' / 'Tier' =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(t.splitlines(), 1):
        if "const-string" in line and any(k in line for k in ("Locked", "locked", "kh\u00f3a", "kho\u00e1", "Tier ", "G\u00f3i ")):
            print(f"{f.relative_to(SM)}:{i}: {line.strip()[:220]}")
