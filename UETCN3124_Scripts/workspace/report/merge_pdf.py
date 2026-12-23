#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge cover PDF (full A4 double-border pages) and body PDF into one draft PDF."""
import sys
import pymupdf

cover, body, out = sys.argv[1], sys.argv[2], sys.argv[3]
doc = pymupdf.open()
for src in (cover, body):
    with pymupdf.open(src) as d:
        doc.insert_pdf(d)
doc.save(out, garbage=4, deflate=True)
doc.close()
print("Merged", cover, "+", body, "->", out)
