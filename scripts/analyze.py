#!/usr/bin/env python3
"""Recon pass 19: us1/ts1 tier label usage + all b41/e41/rk label builders."""
import pathlib
import re

SM = pathlib.Path("work/dec/smali")

def show_callers(cls: str, limit=40):
    print(f"\n===== callers of L{cls}; =====")
    hits = 0
    for f in sorted(SM.rglob("*.smali")):
        if f.stem == cls:
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        if f"L{cls};" in t:
            print(" FILE", f.relative_to(SM))
            for i, l in enumerate(t.splitlines(), 1):
                if f"L{cls};" in l:
                    print(f"   {i}: {l.strip()[:200]}")
                    hits += 1
                    if hits > limit:
                        return

show_callers("us1")
show_callers("ts1")
show_callers("b41", 80)
show_callers("e41", 80)

print("\n===== us1.smali full =====")
p = SM / "us1.smali"
print(p.read_text(encoding="utf-8", errors="ignore")[:8000] if p.exists() else "missing")

print("\n===== rk.smali around subscription_tier/models =====")
t = (SM / "rk.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
for i, l in enumerate(t):
    if "subscription_tier" in l or "Le41;" in l or "Lb41;" in l or "TranslationModelDto" in l:
        s, e = max(0, i - 8), min(len(t) - 1, i + 10)
        print(f"\n--- rk line {i+1}: {l.strip()}")
        for k in range(s, e + 1):
            print(f"{k+1:5}: {t[k].rstrip()[:200]}")

print("\n===== ALL smali referencing Ld41; outside known =====")
known = {"d41.smali", "e41.smali", "b41.smali", "a41.smali", "rk.smali", "g41.smali", "sx1.smali"}
for f in sorted(SM.rglob("*.smali")):
    if f.name in known:
        continue
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "Ld41;" in t or "d41;" in t:
        print(" ", f.relative_to(SM))
