#!/usr/bin/env python3
"""Recon pass 11: Vietnamese strings live in split config.vi.apk. Decode it, map lock label -> resource -> smali users."""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(".")
JAVA = "java"
APKTOOL = ROOT / "tools" / "apktool.jar"
VI_APK = ROOT / "work" / "xapk" / "config.vi.apk"
VI_OUT = ROOT / "work" / "dec_vi"

if not VI_OUT.exists():
    res = subprocess.run([JAVA, "-jar", str(APKTOOL), "d", "-f", str(VI_APK), "-o", str(VI_OUT)],
                         capture_output=True, text=True)
    print("decode vi rc=", res.returncode)
    print(res.stderr[-1500:])

print("\n===== VI STRINGS WITH LOCK / GOI =====")
names = []
vi_dir = VI_OUT / "res"
for sf in sorted(vi_dir.glob("values*/strings.xml")):
    print("file:", sf.relative_to(VI_OUT))
    for line in sf.read_text(encoding="utf-8", errors="ignore").splitlines():
        low = line.lower()
        if any(k in low for k in ("khóa", "khoá", "gói", "locked")):
            print(f"  {line.strip()[:220]}")
            m = re.search(r'name="([^"]+)"', line)
            if m:
                names.append(m.group(1))

print("names:", names)

print("\n===== BASE STRINGS FOR THESE NAMES + IDS =====")
DEC = ROOT / "work" / "dec"
base_strings = {}
for sf in sorted((DEC / "res").glob("values/strings.xml")):
    for line in sf.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.search(r'name="([^"]+)"', line)
        if m and m.group(1) in names:
            base_strings[m.group(1)] = line.strip()
            print("  base:", line.strip()[:220])

ids = {}
pub = DEC / "res" / "values" / "public.xml"
if pub.exists():
    for line in pub.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.search(r'type="string"\s+name="([^"]+)"\s+id="(0x[0-9a-f]+)"', line)
        if m and m.group(1) in names:
            ids[m.group(1)] = m.group(2)
            print("  id:", m.group(1), m.group(2))
else:
    print("no public.xml")

print("\n===== SMALI USING THESE IDS =====")
SM = DEC / "smali"
for name, idhex in ids.items():
    print("--", name, idhex)
    pat = re.compile(re.escape(idhex), re.I)
    for f in sorted(SM.rglob("*.smali")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if pat.search(t):
            print("  ", f.relative_to(SM))

print("\n===== JADX SOURCES WITH R.string NAME =====")
SRC = ROOT / "work" / "jadx" / "sources"
for name in names:
    print("--", name)
    for f in sorted(SRC.rglob("*.java")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if name in t:
            for i, line in enumerate(t.splitlines(), 1):
                if name in line:
                    print(f"  {f.relative_to(SRC)}:{i}: {line.strip()[:200]}")
