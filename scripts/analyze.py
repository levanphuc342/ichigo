#!/usr/bin/env python3
"""Recon pass 22: locate the literal label bytes in every APK and trace rk/b41."""
import pathlib
import re
import subprocess
import zipfile

WORK = pathlib.Path("work")
DEC = WORK / "dec"
SM = DEC / "smali"

PHRASES = ["b\u1ecb kh\u00f3a", "kh\u00f3a", "kho\u00e1", "G\u00f3i 2", "g\u00f3i 2", "b\u1ecb kho\u00e1"]

print("===== RAW SCAN all XAPK APKs for phrases (utf-8 + utf-16le) =====", flush=True)
encs = [("utf8", lambda s: s.encode("utf-8")), ("utf16le", lambda s: s.encode("utf-16le"))]
for apk in sorted((WORK / "xapk").glob("*.apk")):
    try:
        z = zipfile.ZipFile(apk)
    except Exception as e:
        print("skip", apk.name, e, flush=True)
        continue
    for info in z.infolist():
        if info.file_size > 40_000_000:
            continue
        data = z.read(info.filename)
        for phrase in PHRASES:
            for ename, fn in encs:
                needle = fn(phrase)
                pos = data.find(needle)
                if pos >= 0:
                    a = max(0, pos - 80)
                    b = min(len(data), pos + 160)
                    chunk = data[a:b]
                    try:
                        txt = chunk.decode("utf-8", errors="replace")
                    except Exception:
                        txt = repr(chunk)
                    print(f"HIT apk={apk.name} entry={info.filename} phrase={phrase!r} enc={ename} off={pos} ctx={txt!r}", flush=True)
                    break

print("\n===== b41.smali full =====", flush=True)
p = SM / "b41.smali"
print(p.read_text(encoding="utf-8", errors="ignore")[:6000] if p.exists() else "missing", flush=True)

print("\n===== rk.smali methods list =====", flush=True)
rk = (SM / "rk.smali").read_text(encoding="utf-8", errors="ignore")
for m in re.finditer(r"^\.method.*$", rk, re.M):
    ln = rk[:m.start()].count("\n") + 1
    print(f"{ln}: {m.group(0)}", flush=True)

print("\n===== rk.smali all const-string and field puts around model/tier =====", flush=True)
rkl = rk.splitlines()
for i, l in enumerate(rkl, 1):
    if "const-string" in l:
        print(f"{i:5}: {l.strip()[:220]}", flush=True)

print("\n===== rk.smali lines 620-980 =====", flush=True)
for i in range(619, min(980, len(rkl))):
    print(f"{i+1:5}: {rkl[i]}", flush=True)

print("\n===== ALL smali const-string with tier/lock/premium/g\u00f3i/kh\u00f3a =====", flush=True)
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    for idx, line in enumerate(t.splitlines(), 1):
        if "const-string" in line:
            low = line.lower()
            if any(k in low for k in ("tier", "lock", "premium", "khoa", "g\u00f3i", "g\u00f3i", "requires", "upgrade")):
                print(f"{f.relative_to(SM)}:{idx}: {line.strip()[:220]}", flush=True)

print("\n===== m41.smali methods e f g h j k bodies =====", flush=True)
m41 = (SM / "m41.smali").read_text(encoding="utf-8", errors="ignore")
lines = m41.splitlines()
starts = [(i, l) for i, l in enumerate(lines) if l.startswith(".method ")]
for n, (i, l) in enumerate(starts):
    if any(l.startswith(f".method public final {x}(") for x in ("e", "f", "g", "h", "j", "k")):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        print(f"\n--- {l.strip()} (line {i+1})", flush=True)
        for k in range(i, min(end, i + 260)):
            print(f"{k+1:5}: {lines[k].rstrip()[:220]}", flush=True)
