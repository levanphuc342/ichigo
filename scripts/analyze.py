#!/usr/bin/env python3
"""Recon pass 5: read tier checks in UI (zv, f9) and subscription update (ie)."""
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


def show(rel: str, limit: int = 18000) -> None:
    p = SRC / rel
    print(f"\n===== {rel} exists={p.exists()} bytes={p.stat().st_size if p.exists() else 0} =====")
    if p.exists():
        print(p.read_text(encoding="utf-8", errors="ignore")[:limit])


show("defpackage/zv.java", 18000)

p = SRC / "defpackage/f9.java"
print(f"\n===== f9.java exists={p.exists()} lines around 577 =====")
if p.exists():
    lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    print("\n".join(f"{i}: {lines[i-1]}" for i in range(max(1, 500), min(len(lines), 700) + 1)))

show("defpackage/ie.java", 18000)

print("\n===== TIER LITERAL MATCHES =====")
pat = re.compile(r'"(free|basic|pro|premium|ultra|tier[a-z0-9_]*)"', re.I)
hits = 0
for f in sorted(SRC.rglob("*.java")):
    rel = str(f.relative_to(SRC)).replace("\\", "/")
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(txt.splitlines(), 1):
        if pat.search(line):
            print(f"{rel}:{i}: {line.strip()[:200]}")
            hits += 1
            if hits > 250:
                print("... truncated")
                raise SystemExit(0)
print("literal hits:", hits)
