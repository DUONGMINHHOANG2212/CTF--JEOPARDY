#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Overlay KLTN-style page numbers onto the rendered PDF.
- physical page 1 (cover): no number
- front matter pages before section 1: lower-case roman (i, ii, ...)
- from section 1 onward: arabic 1, 2, 3, ... (references & appendix continue)
Usage: python add_page_numbers.py draft.pdf final.pdf <section1_physical_page>
"""
import sys
import pymupdf

inp, outp = sys.argv[1], sys.argv[2]
main_start = int(sys.argv[3])  # 1-based physical page of section 1

ROMAN = [
    (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
    (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
]


def to_roman(n: int) -> str:
    out = []
    for v, s in ROMAN:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)


doc = pymupdf.open(inp)
for idx, page in enumerate(doc):
    phys = idx + 1
    if phys == 1:
        continue
    if phys < main_start:
        label = to_roman(phys - 1)       # page 2 -> i, page 3 -> ii, ...
    else:
        label = str(phys - (main_start - 1))  # section 1 page -> 1
    # Centered in the bottom margin; bottom margin = 24 mm (~68 pt), content ends ~774 pt.
    rect = pymupdf.Rect(0, 783, page.rect.width, 812)
    page.insert_textbox(
        rect, label,
        fontname="times-roman", fontsize=11, color=(0, 0, 0), align=pymupdf.TEXT_ALIGN_CENTER,
    )

doc.save(outp, garbage=4, deflate=True)
doc.close()
print("Saved", outp, "main_start physical page:", main_start)
