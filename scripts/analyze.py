#!/usr/bin/env python3
"""Recon pass 32: request wrapper tt/$e headers + upload/init payload + probe upload-limit."""
import ssl
import urllib.request
import json
import uuid

ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
req = urllib.request.Request("https://ichigo.moe/public/assets/index-58ca2770.js", headers={"User-Agent": UA})
js = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", errors="ignore")
print("JS LEN", len(js), flush=True)

def near(term, before=400, after=1800, limit=3):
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

for term in ["async function tt", "async function $e", "const Q=", "useV2", "credentials:", "upload/init"]:
    near(term, 300, 1500, 3)

print("\n===== PROBE upload-limit fresh identity =====", flush=True)
cid = str(uuid.uuid4())
fp = "probe-" + cid
body = json.dumps({"clientUuid": cid, "fingerprint": fp}).encode()
for path in ["/translate/as-reader-format/upload-limit", "/metrics?clientUuid=" + cid + "&fingerprint=" + fp]:
    try:
        r = urllib.request.Request("https://ichigo.moe" + path, data=(body if "upload-limit" in path else None), headers={"User-Agent": UA, "Content-Type": "application/json", "Client-Version": "1.0.1", "Origin": "https://ichigo.moe", "Referer": "https://ichigo.moe/"})
        with urllib.request.urlopen(r, timeout=20, context=ctx) as resp:
            print(path, "->", resp.status, resp.read()[:800], flush=True)
    except urllib.error.HTTPError as e:
        print(path, "HTTPERR", e.code, e.read()[:800], flush=True)
    except Exception as e:
        print(path, "ERR", e, flush=True)
