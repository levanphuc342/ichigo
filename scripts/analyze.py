#!/usr/bin/env python3
"""Recon pass 18: hunt unicode-escaped lock label in all smali + full g41 model menu top."""
import pathlib
import re

ROOT = pathlib.Path(".")
SM = ROOT / "work" / "dec" / "smali"

def unescape(s: str) -> str:
    def rep(m):
        try:
            return chr(int(m.group(1), 16))
        except Exception:
            return m.group(0)
    return re.sub(r"\\u([0-9a-fA-F]{4})", rep, s)

print("===== SMALI with decoded unicode containing khoa/goi =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "kh\u00f3a" in t or "kho\u00e1" in t or "g\u00f3i" in t or "b\u1ecb" in t:
        print("raw-utf8:", f.relative_to(SM))
    if "\\u" in t:
        u = unescape(t)
        if any(k in u for k in ("kh\u00f3a", "kho\u00e1", "g\u00f3i", "G\u00f3i", "b\u1ecb kh")):
            print("escaped:", f.relative_to(SM))
            for i, line in enumerate(t.splitlines(), 1):
                ul = unescape(line)
                if any(k in ul for k in ("kh\u00f3a", "kho\u00e1", "g\u00f3i", "G\u00f3i", "b\u1ecb kh")):
                    print(f"  {i}: {ul.strip()[:200]}")

print("\n===== SMALI referencing tier_pro_title id 0x7f0f0104 / tier_basic 0x7f0f00fa / subscription_lock =====")
ids = ["7f0f0104", "7f0f00fa", "7f0f00ff"]
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    low = t.lower()
    for x in ids:
        if x in low:
            print(f"  {f.relative_to(SM)} -> {x}")

print("\n===== g41.smali lines 1-160 (model menu top, maybe label built before branch) =====")
lines = (SM / "g41.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
# find switch case model section: locate line with translation_model
idx = next(i for i, l in enumerate(lines) if "translation_model" in l)
print("translation_model at line", idx + 1)
for k in range(max(0, idx - 260), idx + 1):
    print(f"{k+1:5}: {lines[k].rstrip()}")

print("\n===== ALL smali files with string 'subscription_tier' =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if '"subscription_tier"' in t:
        print(" ", f.relative_to(SM))

print("\n===== ALL smali files with 'translation_model' =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if '"translation_model"' in t:
        print(" ", f.relative_to(SM))
