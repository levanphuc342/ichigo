#!/usr/bin/env python3
"""Recon pass 10 (utf-8 clean): locate the model lock label resource and its users."""
import pathlib
import re

DEC = pathlib.Path("work/dec")
RES = DEC / "res"

print("===== STRINGS (utf-8) =====")
found = []
for sf in sorted(RES.glob("values*/strings.xml")):
    for line in sf.read_text(encoding="utf-8", errors="ignore").splitlines():
        low = line.lower()
        if any(k in low for k in ("khóa", "khoá", "locked", "gói")):
            print(f"{sf.parent.name}: {line.strip()[:220]}")
            m = re.search(r'name="([^"]+)"', line)
            if m:
                found.append(m.group(1))

print("found names:", found)

print("\n===== PUBLIC IDS =====")
ids = {}
pub = RES / "values" / "public.xml"
print("public.xml:", pub.exists())
if pub.exists():
    for line in pub.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.search(r'type="string"\s+name="([^"]+)"\s+id="(0x[0-9a-f]+)"', line)
        if m and m.group(1) in found:
            ids[m.group(1)] = m.group(2)
            print("id:", m.group(1), m.group(2))

print("\n===== JAVA R.string USERS =====")
SRC = pathlib.Path("work/jadx/sources")
for name in found:
    print("--", name)
    for f in sorted(SRC.rglob("*.java")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if name in t:
            for i, line in enumerate(t.splitlines(), 1):
                if name in line:
                    print(f"  {f.relative_to(SRC)}:{i}: {line.strip()[:200]}")

print("\n===== SMALI USERS OF IDS =====")
SM = DEC / "smali"
for name, idhex in ids.items():
    print("--", name, idhex)
    pat = re.compile(re.escape(idhex), re.I)
    for f in sorted(SM.rglob("*.smali")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if pat.search(t):
            print("  ", f.relative_to(SM))

print("\n===== ALL DECODED FILES WITH LOCK WORD (utf-8) =====")
for p in DEC.rglob("*"):
    if not p.is_file() or p.stat().st_size > 8_000_000:
        continue
    try:
        t = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    if "khóa" in t or "khoá" in t:
        rel = str(p.relative_to(DEC))
        if rel.startswith("smali") or "strings.xml" in rel:
            continue
        for i, line in enumerate(t.splitlines(), 1):
            if "khóa" in line or "khoá" in line:
                print(f"{rel}:{i}: {line.strip()[:200]}")
                break
