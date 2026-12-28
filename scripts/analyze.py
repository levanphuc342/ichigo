#!/usr/bin/env python3
"""Recon pass 9: hunt the literal '(bi khoa: goi N)' anywhere in decoded APK."""
import pathlib

ROOT = pathlib.Path("work/dec")
needles = ["bá»‹ khÃ³a", "bá»‹ khoÃ¡", "khÃ³a:", "khoÃ¡:", "khÃ³a: ", "khoÃ¡: ", "khoa:", "locked", "Locked", "gÃ³i 1", "gÃ³i 2", "gÃ³i "]
seen_files = set()
for p in sorted(ROOT.rglob("*")):
    if not p.is_file():
        continue
    try:
        if p.stat().st_size > 8_000_000:
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    for n in needles:
        if n in t:
            rel = str(p.relative_to(ROOT))
            print(f"\n### {rel}  needle={n!r}")
            for i, line in enumerate(t.splitlines(), 1):
                if n in line:
                    print(f"  {i}: {line.strip()[:220]}")
            seen_files.add(rel)
            break

print("\n\ntotal files with hits:", len(seen_files))

print("\n===== sx1.smali =====")
sp = pathlib.Path("work/dec/smali/sx1.smali")
if sp.exists():
    print(sp.read_text(encoding="utf-8", errors="ignore")[:12000])
else:
    print("missing sx1.smali")

print("\n===== overlay html strings =====")
op = ROOT / "assets" / "overlay" / "overlay.html"
if op.exists():
    t = op.read_text(encoding="utf-8", errors="ignore")
    for i, line in enumerate(t.splitlines(), 1):
        low = line.lower()
        if any(k in low for k in ("lock", "tier", "goi", "gÃ³i", "khoa", "khÃ³a", "model")):
            print(f"{i}: {line.strip()[:220]}")
