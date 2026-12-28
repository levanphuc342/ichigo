#!/usr/bin/env python3
"""Recon pass 7: read model-lock predicate e41.b and its callers."""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
JADX = ROOT / "tools" / "jadx" / "bin" / "jadx"
APK = ROOT / "work" / "xapk" / "com.ichigoreadermobile.apk"
OUT = ROOT / "work" / "jadx"
SRC = OUT / "sources"

if not SRC.is_dir():
    subprocess.run([str(JADX), "-d", str(OUT), "--no-res", "-j", "2", str(APK)],
                   capture_output=True, text=True)

for rel in ("defpackage/e41.java", "defpackage/rk.java", "defpackage/b41.java", "defpackage/c41.java"):
    p = SRC / rel
    print(f"\n===== {rel} exists={p.exists()} =====")
    if p.exists():
        print(p.read_text(encoding="utf-8", errors="ignore")[:12000])

print("\n===== CALLERS OF e41 =====")
for f in sorted(SRC.rglob("*.java")):
    rel = str(f.relative_to(SRC)).replace("\\", "/")
    if rel.startswith("defpackage/e41"):
        continue
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(txt.splitlines(), 1):
        if re.search(r"\be41\b", line):
            print(f"{rel}:{i}: {line.strip()[:220]}")

print("\n===== a41.java lines 420-480 =====")
p = SRC / "defpackage/a41.java"
if p.exists():
    lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    print("\n".join(f"{i}: {lines[i-1]}" for i in range(420, min(480, len(lines)) + 1)))

print("\n===== smali e41.smali =====")
sp = ROOT / "work" / "dec" / "smali" / "defpackage" / "e41.smali"
if sp.exists():
    print(sp.read_text(encoding="utf-8", errors="ignore")[:12000])
else:
    print("missing", sp)
