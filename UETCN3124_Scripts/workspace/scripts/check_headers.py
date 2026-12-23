#!/usr/bin/env python3
"""Small evidence helper: print response headers that demonstrate the two root causes.
1) zero-trust: GET / issues the auth cookie (iv.tag.ct) on first visit.
2) california-state-police: CSP is present on /report/:id but absent on /flag.
"""
import sys
import requests

zt = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080"
csp = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8081"

print("=" * 72)
print("1) zero-trust - GET", zt + "/")
r = requests.get(zt + "/", timeout=10)
print("HTTP", r.status_code)
for k in ("Set-Cookie", "Content-Type"):
    print(f"{k}: {r.headers.get(k)}")
print("Cookie format: <b64(iv)>.<b64(authTag)>.<b64(ciphertext)>")
if r.headers.get("Set-Cookie"):
    print("Segments:", [len(x) for x in r.headers["Set-Cookie"].split(";")[0].split("=", 1)[1].split(".")])

print("=" * 72)
print("2) california-state-police")
r = requests.post(csp + "/report", data={"crime": "<b>hello report</b>"}, allow_redirects=False, timeout=10)
loc = r.headers.get("Location")
print(f"POST {csp}/report -> HTTP {r.status_code}, Location: {loc}")
rr = requests.get(csp + loc, timeout=10)
print(f"GET  {csp}{loc} -> HTTP {rr.status_code}")
print("  Content-Security-Policy:", rr.headers.get("Content-Security-Policy"))
print("  Content-Type:", rr.headers.get("Content-Type"))
print("  body:", rr.text)
fr = requests.get(csp + "/flag", timeout=10)
print(f"GET  {csp}/flag -> HTTP {fr.status_code}")
print("  Content-Security-Policy:", fr.headers.get("Content-Security-Policy"))
print("  Content-Type:", fr.headers.get("Content-Type"))
print("  body:", fr.text)
