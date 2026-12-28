#!/usr/bin/env python3
"""Recon pass 3: read billing api + locate every tier check in the app."""
import pathlib
import re

SRC = pathlib.Path("work/jadx/sources")
DEC = pathlib.Path("work/dec")


def show(rel: str, limit: int = 16000) -> None:
    p = SRC / rel
    print(f"\n===== {rel} exists={p.exists()} =====")
    if p.exists():
        print(p.read_text(encoding="utf-8", errors="ignore")[:limit])


for rel in ("defpackage/ei.java", "defpackage/ie.java"):
    show(rel)

print("\n===== TIER + SUBSCRIPTION CALL SITES =====")
pat = re.compile(
    r"getActiveTier\(\)|getRenewalTier\(\)|getSubscription\(\)|activeTier|renewalTier|"
    r"isSubscribed|hasSubscription|entitlement|getSubscriptionTier|"
    r"getShowManageSubscription|getShowExtensionPrompt|SubscriptionConfiguration",
)
skip = ("models/SubscriptionConfiguration", "models/UserConfiguration", "api/GoogleSyncResponse")
hits = 0
for p in sorted(SRC.rglob("*.java")):
    rel = str(p.relative_to(SRC)).replace("\\", "/")
    if any(s in rel for s in skip):
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(txt.splitlines(), 1):
        if pat.search(line):
            print(f"{rel}:{i}: {line.strip()[:200]}")
            hits += 1
            if hits > 400:
                print("... truncated")
                raise SystemExit(0)
print("tier hits:", hits)

print("\n===== TIER STRINGS IN RESOURCES =====")
for sf in DEC.glob("res/values*/strings.xml"):
    for line in sf.read_text(encoding="utf-8", errors="ignore").splitlines():
        low = line.lower()
        if any(k in low for k in ("tier", "premium", "subscribe", "subscription", "free", "pro ")):
            print(f"{sf.name}: {line.strip()[:200]}")
