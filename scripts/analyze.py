#!/usr/bin/env python3
"""Recon pass 30: upload-limit flow, upload init/complete response shapes, quota state."""
import ssl
import urllib.request

ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
req = urllib.request.Request("https://ichigo.moe/public/assets/index-58ca2770.js", headers={"User-Agent": UA})
js = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", errors="ignore")
print("JS LEN", len(js), flush=True)

def near(term, before=900, after=2600, limit=6):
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

for term in ["pC()", "pC(", "uploadLimitResetMinutes", "remainingUploadLimit", "upload/init", "/complete", "coolOffStartEpoch", "credits", "remaining"]:
    near(term, 600, 1600, 8)
