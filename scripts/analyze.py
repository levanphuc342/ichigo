#!/usr/bin/env python3
"""Recon pass 28: inspect eu/g_/p_ lock helpers + eC/current user fetch and endpoints."""
import re
import ssl
import urllib.request

ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"
req = urllib.request.Request("https://ichigo.moe/public/assets/index-58ca2770.js", headers={"User-Agent": UA})
js = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", errors="ignore")
print("JS LEN", len(js), flush=True)

def near(term, before=600, after=1800):
    p = js.find(term)
    print(f"\n===== '{term}' @ {p} =====", flush=True)
    if p >= 0:
        print(js[max(0, p-before):p+after], flush=True)

# definitions likely around model dropdown helpers, near offset 618000..623000
print("\n===== slice 617500..623500 =====", flush=True)
print(js[617500:623500], flush=True)

for term in ["eu=", "function eu(", "eu=(", "g_=", "function g_(", "p_=", "function p_( ", "function eC", "async function eC", 'user"?', "currentUser", "refresh"]:
    if term == "refresh":
        continue
    near(term, 500, 1800)

print("\n===== ALL '/auth' or '/metrics' endpoint occurrences =====", flush=True)
for m in re.finditer(r'["\'`]([^"\'`]*(?:/auth|/metrics|/user|/me)[^"\'`]*)["\'`]', js):
    s = m.group(1)
    if len(s) < 160:
        print(f"@{m.start()}: {s}", flush=True)
