#!/usr/bin/env python3
"""Recon pass 20: m41 methods + e41 full; where model label text built."""
import pathlib
import re

SM = pathlib.Path("work/dec/smali")
m41 = (SM / "m41.smali").read_text(encoding="utf-8", errors="ignore")
print("===== m41 methods =====")
for m in re.finditer(r"^\.method.*$", m41, re.M):
    line_no = m41[:m.start()].count("\n") + 1
    print(f"{line_no}: {m.group(0)}")

lines = m41.splitlines()
for start_pat, end_pat in ((".method public final e()", ".end method"),):
    pass
for i, l in enumerate(lines):
    if "Le41;->" in l or "Lb41;->" in l or "tier" in l.lower() or "kh\u00f3a" in l.lower():
        s, e = max(0, i - 6), min(len(lines) - 1, i + 8)
        print(f"\n--- m41 line {i+1}: {l.strip()}")
        for k in range(s, e + 1):
            print(f"{k+1:5}: {lines[k].rstrip()[:200]}")

print("\n===== e41.smali full =====")
e41 = (SM / "e41.smali").read_text(encoding="utf-8", errors="ignore")
print(e41[:12000])

print("\n===== ALL smali files with method e()Ljava/lang/String; or similar selected-model getters =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "translation_model" in t:
        print("FILE", f.relative_to(SM), "methods:")
        for m in re.finditer(r"^\.method.*$", t, re.M):
            print("   ", m.group(0)[:160])
