#!/usr/bin/env python3
"""Recon pass 24: tier flow from /metrics to WebView localStorage, callers and initial injection."""
import pathlib
import re

SM = pathlib.Path("work/dec/smali")

def show_lines(rel, start, end, maxlen=240):
    p = SM / rel
    lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    print(f"\n===== {rel} lines {start}-{end} =====", flush=True)
    for i in range(max(0, start - 1), min(len(lines), end)):
        print(f"{i+1:5}: {lines[i].rstrip()[:maxlen]}", flush=True)

def find_xrefs(symbol, exclude=()):
    print(f"\n===== xrefs {symbol} =====", flush=True)
    for f in sorted(SM.rglob("*.smali")):
        if f.name in exclude:
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        if symbol in t:
            hits = [(i, l.strip()) for i, l in enumerate(t.splitlines(), 1) if symbol in l]
            print(f"FILE {f.relative_to(SM)}", flush=True)
            for i, l in hits[:40]:
                print(f"  {i}: {l[:240]}", flush=True)

find_xrefs("Lgf0;")
find_xrefs("Lj52;->")
find_xrefs("getSubscriptionTier")
find_xrefs("getActiveTier")
find_xrefs("getRenewalTier")

print("\n===== ie.smali methods =====", flush=True)
ie = (SM / "ie.smali").read_text(encoding="utf-8", errors="ignore")
for m in re.finditer(r"^\.method.*$", ie, re.M):
    print(f"{ie[:m.start()].count(chr(10))+1}: {m.group(0)}", flush=True)

show_lines("j52.smali", 1, 260)
show_lines("s41.smali", 1, 240)
show_lines("f9.smali", 7620, 7990)
show_lines("f9.smali", 8680, 8780)

print("\n===== gf0.smali full =====", flush=True)
g = (SM / "gf0.smali").read_text(encoding="utf-8", errors="ignore").splitlines()
for i, l in enumerate(g[:210], 1):
    print(f"{i:5}: {l.rstrip()[:240]}", flush=True)
