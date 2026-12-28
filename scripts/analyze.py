#!/usr/bin/env python3
"""Recon pass 14: lock label in overlay/model picker: grep g41 + a41 + callers."""
import pathlib
import re

SM = pathlib.Path("work/dec/smali")
g41 = (SM / "g41.smali").read_text(encoding="utf-8", errors="ignore")
lines = g41.splitlines()
print("g41.smali total lines:", len(lines))

needles = ("e41;->", "a41;->", "d41;->", "b41;->", "getActiveTier", "getSubscriptionTier",
           "subscription_tier", "kh\u00f3a", "kho\u00e1", "g\u00f3i", "G\u00f3i", "b\u1ecb")
for i, line in enumerate(lines):
    if any(n in line for n in needles):
        s = max(0, i - 12)
        e = min(len(lines) - 1, i + 14)
        print(f"\n--- g41 line {i}: {line.strip()}")
        for k in range(s, e + 1):
            print(f"{k:5}: {lines[k].rstrip()[:200]}")

print("\n===== a41.smali =====")
p = SM / "a41.smali"
print("exists:", p.exists())
if p.exists():
    print(p.read_text(encoding="utf-8", errors="ignore")[:12000])

print("\n===== ALL SMALI: a41-> method calls =====")
pat = re.compile(r"La41;->([A-Za-z0-9_$]+)\(")
seen = {}
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    for m in pat.finditer(t):
        seen.setdefault(m.group(1), set()).add(str(f.relative_to(SM)))
for name, files in sorted(seen.items()):
    print(f"{name}: {len(files)} files -> {sorted(files)[:12]}")

print("\n===== ALL SMALI: strings containing 'kh\u00f3a' or 'kho\u00e1' =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "\u00f3" in t or "kh\u00f3a" in t or "kho\u00e1" in t:
        for i, l in enumerate(t.splitlines(), 1):
            if "kh\u00f3a" in l.lower() or "kho\u00e1" in l.lower() or "b\u1ecb kh" in l.lower():
                print(f"{f.relative_to(SM)}:{i}: {l.strip()[:200]}")

print("\n===== ALL SMALI: format strings using getString with active tier =====")
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "getSubscriptionTier" in t or "getActiveTier" in t:
        print("FILE", f.relative_to(SM))
        for i, l in enumerate(t.splitlines(), 1):
            if "getSubscriptionTier" in l or "getActiveTier" in l:
                print(f"  {i}: {l.strip()[:200]}")
