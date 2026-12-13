#!/usr/bin/env python3
"""Idempotently add the mobile helpers to every .html file under a folder."""
import sys, pathlib
TAGS = ('<link rel="manifest" href="/manifest.webmanifest">'
        '<meta name="theme-color" content="#0F766E">'
        '<meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="FortuneTech">'
        '<link rel="stylesheet" href="/ft-mobile.css">'
        '<script src="/ft-mobile.js" defer></script>')
ICON = '<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
n = 0
for p in pathlib.Path(sys.argv[1]).rglob("*.html"):
    s = p.read_text(encoding="utf-8")
    if "ft-mobile.css" in s or "</head>" not in s:
        continue
    add = TAGS + ("" if "apple-touch-icon" in s else ICON)
    p.write_text(s.replace("</head>", add + "\n</head>", 1), encoding="utf-8")
    n += 1
print("patched", n)
