#!/usr/bin/env python3
"""Recon pass 6: find the model-lock tier check ("bi khoa: goi 1/2")."""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
JADX = ROOT / "tools" / "jadx" / "bin" / "jadx"
APK = ROOT / "work" / "xapk" / "com.ichigoreadermobile.apk"
OUT = ROOT / "work" / "jadx"
SRC = OUT / "sources"

if not SRC.is_dir():
    res = subprocess.run(
        [str(JADX), "-d", str(OUT), "--no-res", "-j", "2", str(APK)],
        capture_output=True, text=True,
    )
    print("jadx rc=", res.returncode)

print("sources dir exists:", SRC.is_dir())

p = SRC / "com/ichigolabs/ichigo/api/TranslationModelDto.java"
print(f"\n===== TranslationModelDto.java exists={p.exists()} =====")
if p.exists():
    print(p.read_text(encoding="utf-8", errors="ignore")[:8000])

p = SRC / "defpackage/d41.java"
print(f"\n===== d41.java exists={p.exists()} =====")
if p.exists():
    print(p.read_text(encoding="utf-8", errors="ignore")[:4000])

print("\n===== LOCK / TIER PATTERN SITES =====")
pat = re.compile(r'"tier-[^"]*"|getTier\(\)|\bd41\b|isLocked|is_locked|locked|requiredTier|minTier|tierRequired|modelTier')
hits = 0
for f in sorted(SRC.rglob("*.java")):
    rel = str(f.relative_to(SRC)).replace("\\", "/")
    if "models/SubscriptionConfiguration" in rel or "models/UserConfiguration" in rel or "api/GoogleSyncResponse" in rel:
        continue
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(txt.splitlines(), 1):
        if pat.search(line):
            print(f"{rel}:{i}: {line.strip()[:220]}")
            hits += 1
            if hits > 300:
                print("... truncated")
                raise SystemExit(0)
print("pattern hits:", hits)

print("\n===== VI STRINGS WITH LOCK / TIER =====")
for sf in (ROOT / "work" / "dec").glob("res/values-vi/strings.xml"):
    for line in sf.read_text(encoding="utf-8", errors="ignore").splitlines():
        low = line.lower()
        if any(k in low for k in ("khÃ³a", "khoÃ¡", "gÃ³i", "háº¿t háº¡n", "nÃ¢ng cáº¥p")):
            print(line.strip()[:200])
