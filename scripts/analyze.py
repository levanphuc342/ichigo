#!/usr/bin/env python3
"""Recon pass 12: find where the model picker decides a model is locked."""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
DEC = ROOT / "work" / "dec"
VI = ROOT / "work" / "dec_vi"
SRC = ROOT / "work" / "jadx" / "sources"

if not (VI / "res" / "values-vi" / "strings.xml").exists():
    res = subprocess.run(
        ["java", "-jar", "tools/apktool.jar", "d", "-f",
         "work/xapk/config.vi.apk", "-o", str(VI)],
        capture_output=True, text=True,
    )
    print("decode vi rc=", res.returncode)

if not SRC.is_dir():
    res = subprocess.run(
        ["tools/jadx/bin/jadx", "-d", "work/jadx", "--no-res", "-j", "2",
         "work/xapk/com.ichigoreadermobile.apk"],
        capture_output=True, text=True,
    )
    print("jadx rc=", res.returncode)

print("===== BASE STRINGS: lock / tier / model =====")
for line in (DEC / "res" / "values" / "strings.xml").read_text(encoding="utf-8", errors="ignore").splitlines():
    low = line.lower()
    if ("lock" in low or "tier" in low or "model" in low) and "string name" in low:
        print(" ", line.strip()[:240])

print("\n===== VI STRINGS: bi khoa / goi =====")
vi_hits = []
vi_file = VI / "res" / "values-vi" / "strings.xml"
if not vi_file.exists():
    vi_file = next(VI.rglob("strings.xml"), None)
print("vi_file:", vi_file)
for line in (vi_file.read_text(encoding="utf-8", errors="ignore").splitlines() if vi_file else []):
    low = line.lower()
    if any(k in low for k in ("kh\u00f3a", "kho\u00e1", "b\u1ecb", "g\u00f3i")):
        print(" ", line.strip()[:240])
        m = re.search(r'name="([^"]+)"', line)
        if m:
            vi_hits.append(m.group(1))

print("\nvi hit names:", vi_hits)

print("\n===== SMALI: TranslationModelDto users (non serializer) =====")
SM = DEC / "smali"
users = []
for p in sorted(SM.rglob("*.smali")):
    if "TranslationModelDto" in p.name or "serializer" in p.name.lower():
        continue
    t = p.read_text(encoding="utf-8", errors="ignore")
    if "TranslationModelDto" in t:
        users.append((p, t))
        print(" ", p.relative_to(SM))
        for ln in t.splitlines():
            if "TranslationModelDto" in ln:
                print("      ", ln.strip()[:200])

print("\n===== SMALI: d41 enum usage (getTier / tier checks) =====")
for p in sorted(SM.rglob("*.smali")):
    t = p.read_text(encoding="utf-8", errors="ignore")
    if "Ld41;" in t and p.name not in ("d41.smali", "e41.smali", "b41.smali", "a41.smali", "rk.smali"):
        rel = str(p.relative_to(SM))
        lines = [l.strip() for l in t.splitlines() if "Ld41;" in l or "d41->" in l]
        print(f"-- {rel} ({len(lines)} lines)")
        for l in lines[:25]:
            print("     ", l[:200])

print("\n===== JADX: b41 / d41 / rk / model picker sources =====")
for rel in ("defpackage/b41.java", "defpackage/d41.java", "defpackage/rk.java"):
    p = SRC / rel
    print(f"\n----- {rel} exists={p.exists()} -----")
    if p.exists():
        print(p.read_text(encoding="utf-8", errors="ignore")[:6000])

print("\n===== JADX files whose name starts with a41/ model list =====")
for p in sorted(SRC.rglob("*.java")):
    nm = p.name.lower()
    if any(k in nm for k in ("modelpicker", "modelselect", "modeladapter", "modelitem", "modeloption")):
        print(" ", p.relative_to(SRC))
