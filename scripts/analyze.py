#!/usr/bin/env python3
"""Recon pass 27: inspect web bundle logic for subscriptionTier + locked labels + user sync."""
import re
import ssl
import urllib.request

ctx = ssl.create_default_context()
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
        return r.read()

js = get("https://ichigo.moe/public/assets/index-58ca2770.js").decode("utf-8", errors="ignore")
print("JS LEN", len(js), flush=True)

def show_all(term, window=600, limit=25):
    print(f"\n===== ALL '{term}' occurrences =====", flush=True)
    start = 0
    n = 0
    while True:
        p = js.find(term, start)
        if p < 0 or n >= limit:
            break
        print(f"\n--- @{p} idx{n}", flush=True)
        print(js[max(0, p-window):p+window], flush=True)
        start = p + len(term)
        n += 1
    print(f"(total shown {n})", flush=True)

show_all("lockedTier2Label", 700, 15)
show_all("subscriptionTier", 500, 40)
show_all("localStorage", 300, 30)

print("\n===== API endpoints strings in JS =====", flush=True)
paths = sorted(set(re.findall(r'["\'`](/[a-zA-Z0-9_\-/]*(?:auth|user|metrics|subscription|me|account|login|refresh)[a-zA-Z0-9_\-/]*)["\'`]', js)))
for p in paths[:120]:
    print(p, flush=True)

print("\n===== tier-2 occurrences (max 40) =====", flush=True)
show_all("tier-2", 350, 40)
