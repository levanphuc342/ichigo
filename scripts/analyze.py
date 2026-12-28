#!/usr/bin/env python3
"""Recon pass 13: dump s41 + g41 smali and jadx, find lock label 'Bi khoa: Goi N'."""
import pathlib
import subprocess

ROOT = pathlib.Path(".")
DEC = ROOT / "work" / "dec"
SRC = ROOT / "work" / "jadx" / "sources"

if not SRC.is_dir():
    subprocess.run(["tools/jadx/bin/jadx", "-d", "work/jadx", "--no-res", "-j", "2",
                    "work/xapk/com.ichigoreadermobile.apk"], capture_output=True, text=True)

for rel in ("smali/s41.smali", "smali/g41.smali", "smali/sx1.smali"):
    p = DEC / rel
    print(f"\n===== {rel} exists={p.exists()} size={p.stat().st_size if p.exists() else 0} =====")
    if p.exists():
        print(p.read_text(encoding="utf-8", errors="ignore")[:16000])

for rel in ("defpackage/s41.java", "defpackage/g41.java", "defpackage/sx1.java"):
    p = SRC / rel
    print(f"\n===== {rel} exists={p.exists()} =====")
    if p.exists():
        print(p.read_text(encoding="utf-8", errors="ignore")[:16000])

print("\n===== JADX: any file with 'Bi khoa' / 'bị khóa' / 'Goi ' format =====")
for p in sorted(SRC.rglob("*.java")):
    t = p.read_text(encoding="utf-8", errors="ignore")
    low = t.lower()
    if ("kh\u00f3a" in low or "kho\u00e1" in low or "g\u00f3i" in low) and ("s41" in p.name or "a41" in p.name or "g41" in p.name or "s41" in t or "b41" in t):
        print("  ", p.relative_to(SRC))
        for i, line in enumerate(t.splitlines(), 1):
            if "kh\u00f3a" in line.lower() or "kho\u00e1" in line.lower() or "g\u00f3i" in line.lower():
                print(f"     {i}: {line.strip()[:220]}")
