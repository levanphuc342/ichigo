#!/usr/bin/env python3
"""Recon pass 8: where does the '(bi khoa: goi N)' label come from.""" 
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
JADX = ROOT / "tools" / "jadx" / "bin" / "jadx"
APK = ROOT / "work" / "xapk" / "com.ichigoreadermobile.apk"
OUT = ROOT / "work" / "jadx"
SRC = OUT / "sources"
SM = ROOT / "work" / "dec" / "smali"

if not SRC.is_dir():
    subprocess.run([str(JADX), "-d", str(OUT), "--no-res", "-j", "2", str(APK)],
                   capture_output=True, text=True)

print("\n===== STRINGS WITH LOCK / TIER =====")
for sf in sorted((ROOT / "work" / "dec").glob("res/values*/strings.xml")):
    for line in sf.read_text(encoding="utf-8", errors="ignore").splitlines():
        if any(k in line.lower() for k in ("khÃ³a", "khoÃ¡", "locked", "gÃ³i", "tier")):
            print(f"{sf.parent.name}/{sf.name}: {line.strip()[:220]}")

print("\n===== SMALI CALLS TO TranslationModelDto.getTier / getDisplayName / getModelId =====")
pat = re.compile(r"TranslationModelDto;->(get\w+)\(\)")
seen = {}
for p in SM.rglob("*.smali"):
    t = p.read_text(encoding="utf-8", errors="ignore")
    for m in pat.finditer(t):
        key = (str(p.relative_to(SM)), m.group(1))
        seen.setdefault(key, 0)
        seen[key] += 1
for (rel, fn), n in sorted(seen.items()):
    print(f"{rel} -> {fn} x{n}")

print("\n===== SMALI FILES REFERENCING TranslationModelDto =====")
for p in sorted(SM.rglob("*.smali")):
    t = p.read_text(encoding="utf-8", errors="ignore")
    if "TranslationModelDto" in t and p.name not in ("TranslationModelDto.smali",):
        rel = str(p.relative_to(SM))
        if "TranslationModelDto$" in p.name or "serializer" in p.name:
            continue
        sigs = [s.strip() for s in re.findall(r"^\.method.*$", t, re.M)]
        print(f"{rel} methods={len(sigs)}")
        for s in sigs[:30]:
            print("   ", s[:200])
