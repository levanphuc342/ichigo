#!/usr/bin/env python3
"""Recon pass 34: auth cookie/token flow + anonymous upload-init probe."""
import re
import ssl
import urllib.request
import urllib.error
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

for term in ["auth/login", "auth/signup", "/signup", "document.cookie", "credentials", "localStorage", "withCredentials"]:
    near(term, 300, 1300, 3)

print("\n===== PROBE anonymous upload init + limit =====", flush=True)
cid = str(uuid.uuid4())
fp = "fp-" + str(uuid.uuid4()) + str(uuid.uuid4())
def call(path, payload=None, method="POST"):
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request("https://ichigo.moe" + path, data=data, method=method, headers={"User-Agent": UA, "Content-Type": "application/json", "Client-Version": "1.0.1", "Origin": "https://ichigo.moe", "Referer": "https://ichigo.moe/"})
    try:
        with urllib.request.urlopen(r, timeout=25, context=ctx) as resp:
            print(path, "->", resp.status, dict(resp.headers), resp.read()[:1200], flush=True)
    except urllib.error.HTTPError as e:
        print(path, "HTTPERR", e.code, dict(e.headers), e.read()[:1200], flush=True)
    except Exception as e:
        print(path, "ERR", repr(e), flush=True)

lim = {"clientUuid": cid, "fingerprint": fp}
call("/translate/as-reader-format/upload-limit", lim)
call("/translate/as-reader-format/upload-limit", lim)
call("/translate/as-reader-format/upload/init", {"fileName": "a.png", "fileSize": 1234, "lastModified": 1700000000000, "contentType": "image/png", "targetLangCode": "vi", "translationModel": "gemini-flash", "useV2": False, "clientUuid": cid, "fingerprint": fp})
call("/translate/models/upload", None, "GET")
