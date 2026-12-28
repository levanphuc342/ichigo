#!/usr/bin/env python3
"""Recon pass 26: find remote web app URL and inspect its JS for the locked-model label / tier source."""
import pathlib
import re
import urllib.request
import ssl
import json

SM = pathlib.Path("work/dec/smali")

print("===== URLs in smali const-string =====", flush=True)
urls = set()
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(r'const-string[^\n]*"(https?://[^"]+)"', t):
        urls.add((m.group(1), f.name))
for u, fn in sorted(urls):
    print(f"{fn}: {u}", flush=True)

print("\n===== loadUrl / WebView url strings =====", flush=True)
for f in sorted(SM.rglob("*.smali")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "loadUrl(" in t:
        lines = t.splitlines()
        for i, l in enumerate(lines):
            if "loadUrl(" in l:
                ctx = " | ".join(x.strip() for x in lines[max(0, i-12):i+1] if "const-string" in x or "loadUrl" in x)
                print(f"{f.relative_to(SM)}:{i+1}: {ctx[:300]}", flush=True)

print("\n===== main page + JS bundle scan =====", flush=True)
ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"

def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return r.geturl(), r.read()

seeds = ["https://ichigo.moe", "https://ichigo.moe/", "https://www.ichigo.moe/"]
html = None
base_url = None
for u in seeds:
    try:
        final, data = get(u)
        text = data.decode("utf-8", errors="ignore")
        print(f"FETCH {u} -> {final} len={len(data)}", flush=True)
        if html is None:
            html, base_url = text, final
    except Exception as e:
        print(f"FETCH FAIL {u}: {e}", flush=True)

if html:
    print("HTML head:", html[:500].replace("\n", " "), flush=True)
    srcs = re.findall(r'<script[^>]+src=["\']([^"\']+)["\']', html)
    links = re.findall(r'<link[^>]+href=["\']([^"\']+)["\']', html)
    print("SCRIPTS:", srcs[:30], flush=True)
    print("LINKS:", links[:20], flush=True)
    assets = []
    for s in srcs + links:
        if s.startswith("//"):
            s = "https:" + s
        elif s.startswith("/"):
            s = "https://ichigo.moe" + s
        elif not s.startswith("http"):
            s = "https://ichigo.moe/" + s
        if s not in assets:
            assets.append(s)
    # also scan inline scripts for phrases
    html_text = html
    for phrase in ["b\u1ecb kh\u00f3a", "kh\u00f3a", "G\u00f3i 2", "subscriptionTier"]:
        if phrase in html_text:
            p = html_text.find(phrase)
            print(f"INLINE HIT {phrase!r}: {html_text[max(0,p-200):p+300]!r}", flush=True)
    for a in assets:
        if not any(x in a for x in (".js", ".mjs", ".css")):
            continue
        try:
            final, data = get(a, timeout=30)
            txt = data.decode("utf-8", errors="ignore")
            print(f"ASSET {a} -> final={final} len={len(data)}", flush=True)
            hits = 0
            for phrase in ["b\u1ecb kh\u00f3a", "kh\u00f3a", "G\u00f3i 2", "g\u00f3i 2", "subscriptionTier", "tier-2", "tier_2"]:
                start = 0
                while True:
                    p = txt.find(phrase, start)
                    if p < 0:
                        break
                    print(f"  HIT {phrase!r} @ {p}: {txt[max(0,p-220):p+320]!r}", flush=True)
                    hits += 1
                    start = p + len(phrase)
                    if hits > 30:
                        break
                if hits > 30:
                    break
            if "subscriptionTier" in txt and hits == 0:
                print("  (has subscriptionTier but no printed hits)", flush=True)
        except Exception as e:
            print(f"ASSET FAIL {a}: {e}", flush=True)
