#!/usr/bin/env python3
"""Recon pass 4: decompile once, read billing api + every tier check."""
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
    if not SRC.is_dir():
        print(res.stdout[-3000:])
        print(res.stderr[-3000:])
        raise SystemExit(1)

print("sources dir exists:", SRC.is_dir())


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
    r"getShowManageSubscription|getShowExtensionPrompt",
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
