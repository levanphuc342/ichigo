#!/usr/bin/env python3
"""Recon pass 15: exact lock-label branch in g41 + resource strings."""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
SM = ROOT / "work" / "dec" / "smali"
SRC = ROOT / "work" / "jadx" / "sources"
DEC = ROOT / "work" / "dec"
VI = ROOT / "work" / "dec_vi"

if not (VI / "res" / "values-vi" / "strings.xml").exists():
    subprocess.run(["java", "-jar", "tools/apktool.jar", "d", "-f", "-q",
                    "work/xapk/config.vi.apk", "-o", str(VI)], capture_output=True, text=True)
if not SRC.is_dir():
    subprocess.run(["tools/jadx/bin/jadx", "-d", "work/jadx", "--no-res", "-j", "2",
                    "work/xapk/com.ichigoreadermobile.apk"], capture_output=True, text=True)

lines = (SM / "g41.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
print("===== g41.smali lines 2040-2160 =====")
for k in range(2039, min(2160, len(lines))):
    print(f"{k+1:5}: {lines[k].rstrip()}")

print("\n===== g41.smali lines 1600-1835 =====")
for k in range(1599, 1835):
    print(f"{k+1:5}: {lines[k].rstrip()}")

print("\n===== g41 smali strings (const-string) =====")
for k, l in enumerate(lines, 1):
    if "const-string" in l or "getString" in l or "R$string" in l or "toString" in l:
        print(f"{k:5}: {l.strip()[:200]}")

print("\n===== BASE STRINGS lock/tier/model/tier =====")
for line in (DEC / "res" / "values" / "strings.xml").read_text(encoding="utf-8", errors="ignore").splitlines():
    low = line.lower()
    if any(k in low for k in ("locked", "lock", "tier_", "model")) and "string name" in low:
        print(" ", line.strip()[:220])

print("\n===== VI STRINGS lock/goi/bi khoa =====")
vif = VI / "res" / "values-vi" / "strings.xml"
print("vi exists:", vif.exists())
if vif.exists():
    for line in vif.read_text(encoding="utf-8", errors="ignore").splitlines():
        low = line.lower()
        if any(k in low for k in ("kh\u00f3a", "kho\u00e1", "g\u00f3i", "b\u1ecb")) and "string name" in low:
            print(" ", line.strip()[:220])

print("\n===== JADX g41.java relevant lines =====")
p = SRC / "defpackage" / "g41.java"
print("exists:", p.exists(), "size:", p.stat().st_size if p.exists() else 0)
if p.exists():
    t = p.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(t.splitlines(), 1):
        if any(k in line for k in ("subscription_tier", "e41.", "bi khoa", "b\u1ecb kh\u00f3a", "G\u00f3i", "g\u00f3i")):
            print(f"{i}: {line.strip()[:240]}")
