#!/usr/bin/env python3
"""Recon pass 2: decompile with jadx, dump subscription entry points, list callers."""
import pathlib
import subprocess

ROOT = pathlib.Path(".")
JADX = ROOT / "tools" / "jadx" / "bin" / "jadx"
APK = ROOT / "work" / "xapk" / "com.ichigoreadermobile.apk"
OUT = ROOT / "work" / "jadx"

if not OUT.exists():
    res = subprocess.run(
        [str(JADX), "-d", str(OUT), "--no-res", "-j", "2", str(APK)],
        capture_output=True, text=True,
    )
    print("jadx rc=", res.returncode)
    if res.returncode != 0:
        print(res.stdout[-2000:])
        print(res.stderr[-2000:])

SRC = OUT / "sources"
print("sources dir exists:", SRC.is_dir())

WANT = [
    "com/ichigolabs/ichigo/api/GoogleSyncResponse.java",
    "com/ichigolabs/ichigo/models/SubscriptionConfiguration.java",
    "com/ichigolabs/ichigo/models/UserConfiguration.java",
]

for rel in WANT:
    p = SRC / rel
    print(f"\n===== {rel} exists={p.exists()} =====")
    if p.exists():
        t = p.read_text(encoding="utf-8", errors="ignore")
        print(t[:12000])

print("\n===== CALLERS =====")
needles = ["getActiveTier", "activeTier", "is_active", "toSubscriptionConfiguration",
           "getSubscription", "SubscriptionConfiguration", "subscriptionSource",
           "getRenewalTier", "renewalTier"]
hits = 0
for p in sorted(SRC.rglob("*.java")):
    t = p.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(t.splitlines(), 1):
        if any(n in line for n in needles):
            rel = p.relative_to(SRC)
            print(f"{rel}:{i}: {line.strip()[:180]}")
            hits += 1
            if hits > 400:
                print("... truncated")
                raise SystemExit(0)
print("caller lines:", hits)
