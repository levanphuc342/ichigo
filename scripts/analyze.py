#!/usr/bin/env python3
"""Recon pass 29: web quota/credits/upload-limit logic and endpoints for freeshop."""
import re
import ssl
import urllib.request

ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
req = urllib.request.Request("https://ichigo.moe/public/assets/index-58ca2770.js", headers={"User-Agent": UA})
js = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", errors="ignore")
print("JS LEN", len(js), flush=True)

def show_terms(term, before=350, after=900, limit=15):
    print(f"\n===== TERM {term!r} =====", flush=True)
    start = 0
    n = 0
    while True:
        p = js.find(term, start)
        if p < 0 or n >= limit:
            break
        print(f"--- @{p}", flush=True)
        print(js[max(0, p-before):p+after], flush=True)
        start = p + len(term)
        n += 1
    print(f"(shown {n})", flush=True)

for term in ["remainingUploadLimit", "uploadLimit", "SET_REMAINING_UPLOAD_LIMIT", "uploadLimitResetMinutes", "remainingLimit", "outOfTranslations", "429", "rateLimit", "getUploadLimit", "pC="]:
    show_terms(term, 300, 900, 12)

print("\n===== API paths in JS =====", flush=True)
paths = sorted(set(re.findall(r'`\$\{Q\}([^`]+)`', js)))
for p in paths:
    print(p, flush=True)
print("\n-- other /translate paths --", flush=True)
for m in sorted(set(re.findall(r'["\'`](/[a-zA-Z0-9_\-/]*(?:translate|upload|limit|quota|credit|usage)[a-zA-Z0-9_\-/]*)["\'`]', js))):
    print(m, flush=True)
