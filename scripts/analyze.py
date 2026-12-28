#!/usr/bin/env python3
"""Recon pass 23: find how subscription tier reaches the WebView UI / JS bridge."""
import pathlib
import re

DEC = pathlib.Path("work/dec")
SM = DEC / "smali"

def dump_methods(fname, patterns=None):
    p = SM / fname
    if not p.exists():
        print("missing", fname, flush=True)
        return
    t = p.read_text(encoding="utf-8", errors="ignore")
    lines = t.splitlines()
    print(f"\n===== {fname} methods =====", flush=True)
    starts = [(i, l) for i, l in enumerate(lines) if l.startswith(".method ")]
    for n, (i, l) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        if patterns and not any(pat in l for pat in patterns):
            continue
        print(f"\n--- {l.strip()} (line {i+1}-{end})", flush=True)
        for k in range(i, end):
            print(f"{k+1:5}: {lines[k].rstrip()[:240]}", flush=True)

for fname in ("gf0.smali", "ie.smali"):
    dump_methods(fname, None if fname == "gf0.smali" else ["updateSubscriptionConfiguration", "a(", "b(", "<init>"])

print("\n===== search all smali for JavascriptInterface / addJavascriptInterface / subscriptionTier / localStorage / evaluateJavascript =====", flush=True)
KEYS = ["JavascriptInterface", "addJavascriptInterface", "subscriptionTier", "localStorage", "evaluateJavascript", "setSubscriptionTier", "getSubscriptionTier", "NativeBridge", "window."]
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    hits = [(i, l) for i, l in enumerate(t.splitlines(), 1) if any(k in l for k in KEYS)]
    if hits:
        print("FILE", f.relative_to(SM), flush=True)
        for i, l in hits[:60]:
            print(f"  {i}: {l.strip()[:240]}", flush=True)

print("\n===== f9.smali around refreshTierFromServer / tier parsing =====", flush=True)
f9 = (SM / "f9.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
for i, l in enumerate(f9):
    if "refreshTierFromServer" in l or "updateSubscriptionConfiguration" in l or "Subscription tier changed" in l:
        print(f"\n--- f9 line {i+1}: {l.strip()}", flush=True)
        for k in range(max(0, i - 30), min(len(f9), i + 60)):
            print(f"{k+1:5}: {f9[k].rstrip()[:240]}", flush=True)

print("\n===== sx1.smali model list build from DTO =====", flush=True)
sx = (SM / "sx1.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
for i, l in enumerate(sx, 1):
    if 180 <= i <= 590:
        print(f"{i:5}: {l.rstrip()[:240]}", flush=True)
