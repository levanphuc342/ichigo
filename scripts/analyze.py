#!/usr/bin/env python3
"""Recon pass 31: jn()/ur() identity, upload/init request+response, quota reducer fields."""
import ssl
import urllib.request

ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
req = urllib.request.Request("https://ichigo.moe/public/assets/index-58ca2770.js", headers={"User-Agent": UA})
js = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", errors="ignore")
print("JS LEN", len(js), flush=True)

def near(term, before=700, after=1800, limit=5):
    print(f"\n===== '{term}' =====", flush=True)
    start = 0
    n = 0
    while n < limit:
        p = js.find(term, start)
        if p < 0:
            break
        print(f"--- @{p} #{n}", flush=True)
        print(js[max(0, p-before):p+after], flush=True)
        start = p + len(term)
        n += 1

for term in ["function jn", "function ur", "clientUuid", "SET_REMAINING_UPLOAD_LIMIT", "uploadLimitResetMinutes:", "remainingUploadLimit:", "uploadLimitRevision", "useV2"]:
    near(term, 600, 1400, 6)
