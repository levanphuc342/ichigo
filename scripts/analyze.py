#!/usr/bin/env python3
"""Read-only recon over decoded smali to locate subscription logic."""
import pathlib
import re

SM = pathlib.Path("work/dec/smali")


def text(p: pathlib.Path) -> str:
    return p.read_text(encoding="utf-8", errors="ignore")


def method_sigs(t: str) -> list[str]:
    return [m.strip() for m in re.findall(r"^\.method.*$", t, re.M)]


def field_sigs(t: str) -> list[str]:
    return [f.strip() for f in re.findall(r"^\.field.*$", t, re.M)]


def model_dump(name: str) -> None:
    found = list(SM.rglob(f"{name}.smali"))
    print(f"\n### MODEL {name} files={len(found)}")
    for p in found:
        t = text(p)
        print(f"--- {p.relative_to(SM)} bytes={len(t)}")
        for f in field_sigs(t):
            print("  ", f[:220])
        for m in method_sigs(t):
            print("  ", m[:220])


def scan_refs(needle: str, label: str) -> None:
    print(f"\n### REFS {label} ({needle})")
    for p in sorted(SM.rglob("*.smali")):
        t = text(p)
        if needle not in t:
            continue
        if p.stem in ("SubscriptionConfiguration", "BillingClient", "BillingClientImpl"):
            continue
        sigs = [s for s in method_sigs(t) if " abstract " not in s]
        print(f"{p.relative_to(SM)}  methods={len(sigs)}")
        for s in sigs[:25]:
            print("    ", s[:180])


print("### MODELS")
for name in ("SubscriptionConfiguration", "UserConfiguration", "User"):
    model_dump(name)

scan_refs("SubscriptionConfiguration", "subscription-config")
scan_refs("com/android/billingclient/api/BillingClient", "billing-client")

print("\n### BOOLEAN METHODS WITH SUB/PRO/PREMIUM NAMES")
suspect = re.compile(r"(sub|pro|prem|entitl|licen|premium|active|valid|paid|purchase|trial)", re.I)
for p in sorted(SM.rglob("*.smali")):
    t = text(p)
    for m in re.findall(r"^\.method[^\n]*\)Z[^\n]*$", t, re.M):
        if suspect.search(m):
            print(f"{p.relative_to(SM)}  {m.strip()[:180]}")

print("\n### BILLING STRING CONSTANTS")
needles = ("inapp", "subs", "productid", "product_id", "premium", "subscription", "purchase", "billing")
for p in sorted(SM.rglob("*.smali")):
    t = text(p)
    for line in t.splitlines():
        if 'const-string' in line:
            low = line.lower()
            if any(n in low for n in needles):
                print(f"{p.relative_to(SM)}  {line.strip()[:200]}")
