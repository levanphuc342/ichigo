#!/usr/bin/env python3
"""Recon pass 25: o82 webview tier subscriber + ie update config + f9 store."""
import pathlib

SM = pathlib.Path("work/dec/smali")

def show(rel, start, end, maxlen=240):
    lines = (SM / rel).read_text(encoding="utf-8", errors="ignore").splitlines()
    print(f"\n===== {rel} {start}-{end} =====", flush=True)
    for i in range(max(0, start - 1), min(len(lines), end)):
        print(f"{i+1:5}: {lines[i].rstrip()[:maxlen]}", flush=True)

show("o82.smali", 5140, 5480)
show("ie.smali", 1030, 1220)
show("f9.smali", 7980, 8130)

print("\n===== all smali lines mentioning subscription_tier or getSubscriptionTier or subscriptionTier =====", flush=True)
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "subscription_tier" in t or "getSubscriptionTier" in t or "subscriptionTier" in t:
        hits = [(i, l.strip()) for i, l in enumerate(t.splitlines(), 1)
                if "subscription_tier" in l or "getSubscriptionTier" in l or "subscriptionTier" in l]
        print("FILE", f.relative_to(SM), flush=True)
        for i, l in hits[:25]:
            print(f"  {i}: {l[:220]}", flush=True)
