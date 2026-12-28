#!/usr/bin/env python3
"""Recon pass 21: trace exact label builder 'bị khóa: Gói 2' across smali + all resources."""
import pathlib
import re

ROOT = pathlib.Path("work/dec")
SM_DIRS = sorted([p for p in ROOT.glob("smali*") if p.is_dir()])
print("SMALI DIRS:", [p.name for p in SM_DIRS], flush=True)

def unescape(s: str) -> str:
    def rep(m):
        try:
            return chr(int(m.group(1), 16))
        except Exception:
            return m.group(0)
    return re.sub(r"\\u([0-9a-fA-F]{4})", rep, s)

TERMS = ["khóa", "khoá", "bị khóa", "Bị khóa", "Gói ", "gói ", "b\u1ecb kh\u00f3a", "G\u00f3i 2"]

print("\n===== ALL RESOURCE FILES WITH TERMS (raw or unicode-escaped) =====", flush=True)
res_hits = 0
for base in list(ROOT.glob("res")) + list(pathlib.Path("work").glob("dec_*/res")):
    for f in sorted(base.rglob("*.xml")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        u = unescape(t)
        if any(x in u for x in TERMS):
            lines = t.splitlines()
            for idx, line in enumerate(lines, 1):
                ul = unescape(line)
                if any(x in ul for x in TERMS):
                    print(f"{f}:{idx}: {line.strip()[:260]}", flush=True)
                    res_hits += 1
                    if res_hits > 160:
                        break
        if res_hits > 160:
            break
    if res_hits > 160:
        break

print("\n===== ALL SMALI FILES WITH TERMS IN const-string (raw/escaped) =====", flush=True)
for sm in SM_DIRS:
    for f in sorted(sm.rglob("*.smali")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(t.splitlines(), 1):
            if "const-string" not in line:
                continue
            ul = unescape(line)
            if any(x in ul for x in TERMS) or ("u1ecb" in line and "u00f3a" in line):
                print(f"{f.relative_to(ROOT)}:{idx}: {ul.strip()[:240]}", flush=True)

print("\n===== g41.smali lines 1790-2165 =====", flush=True)
g41 = (ROOT / "smali" / "g41.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
for i in range(1789, min(2165, len(g41))):
    print(f"{i+1:5}: {g41[i]}", flush=True)

print("\n===== g41.smali ALL const-string with line numbers =====", flush=True)
for i, l in enumerate(g41, 1):
    if "const-string" in l or "Le41;->" in l:
        print(f"{i:5}: {l.strip()[:240]}", flush=True)

print("\n===== d41.smali full =====", flush=True)
p = ROOT / "smali" / "d41.smali"
if p.exists():
    print(p.read_text(encoding="utf-8", errors="ignore")[:6000], flush=True)

print("\n===== gj0.smali around us1/ts1 usages =====", flush=True)
gj = (ROOT / "smali" / "gj0.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
for i, l in enumerate(gj):
    if "Lus1;" in l or "Lts1;" in l:
        print(f"--- gj0 line {i+1}: {l.strip()}", flush=True)
        for k in range(max(0, i - 25), min(len(gj), i + 25)):
            print(f"{k+1:5}: {gj[k].rstrip()[:240]}", flush=True)

print("\n===== ALL smali files containing 'b\u1ecb kh\u00f3a' or 'kh\u00f3a: ' or 'kh\u00f3a:' raw OR unicode escape =====", flush=True)
for sm in SM_DIRS:
    for f in sorted(sm.rglob("*.smali")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if ("kh\u00f3a" in t) or ("kh\\u00f3a" in t) or ("kho\\u00e1" in t) or ("kh\\u00f3" in t):
            print("FILE", f.relative_to(ROOT), flush=True)
            for idx, line in enumerate(t.splitlines(), 1):
                ul = unescape(line)
                if "kh\u00f3a" in ul or "kho\u00e1" in ul or "kh\u00f3" in ul:
                    print(f"  {idx}: {line.strip()[:240]}", flush=True)
