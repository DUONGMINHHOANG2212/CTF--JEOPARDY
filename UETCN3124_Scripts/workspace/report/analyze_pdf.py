#!/usr/bin/env python3
"""Inspect the generated PDF: page count, heading -> page map, and optionally patch TOC.
TOC page numbers use the visible numbering: front matter = i, ii, ... and section 1 = Arabic 1.
"""
import re
import sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
pdf_path = sys.argv[1]
doc = pymupdf.open(pdf_path)
print("PAGES:", doc.page_count)
targets = [
    ("sec-1", "1. Tóm tắt"),
    ("sec-2", "2. Giới thiệu đề tài và mục tiêu"),
    ("sec-3", "3. Bối cảnh challenge và kiến thức nền liên quan"),
    ("sec-3-1", "3.1. Challenge zero-trust"),
    ("sec-3-2", "3.2. Challenge california-state-police"),
    ("sec-4", "4. Môi trường thực nghiệm và công cụ sử dụng"),
    ("sec-5", "5. Quy trình thực hiện từng bước"),
    ("sec-5-1", "5.1. Tái hiện môi trường bằng Docker"),
    ("sec-5-2", "5.2. Khai thác zero-trust"),
    ("sec-5-3", "5.3. Khai thác california-state-police"),
    ("sec-6", "6. Kết quả thu được"),
    ("sec-7", "7. Phân tích kỹ thuật và phân tích phòng thủ"),
    ("sec-7-1", "7.1. Vì sao lời giải hoạt động và điều kiện thành công"),
    ("sec-7-2", "7.2. Biện pháp phòng thủ và dấu hiệu phát hiện"),
    ("sec-7-3", "7.3. Kiểm chứng bản vá và so sánh phương án"),
    ("sec-8", "8. Mở rộng"),
    ("sec-9", "9. Đánh giá"),
    ("sec-10", "10. Kết luận"),
    ("sec-11", "11. Tài liệu tham khảo"),
    ("sec-12", "12. Phụ lục"),
]
pages = [p.get_text() for p in doc]

# Locate the TOC page(s): page containing the "Mục lục" heading and "12. Phụ lục" entry.
toc_idx = 0
for i in range(1, min(8, len(pages))):
    flat = re.sub(r"\s+", " ", pages[i])
    if "Mục lục" in flat and "12. Phụ lục" in flat and ("Thông tin báo cáo" in flat or "Thông tin đồ án" in flat):
        toc_idx = i
start = toc_idx + 1
print("TOC physical page:", toc_idx + 1, "| searching headings from physical page:", start + 1)

found = {}
for key, title in targets:
    for i in range(start, len(pages)):
        flat = re.sub(r"\s+", " ", pages[i])
        if title in flat:
            found[key] = i + 1
            break

front_offset = found.get("sec-1", start + 1) - 1  # physical p -> Arabic p - front_offset
for key, title in targets:
    phys = found.get(key)
    visible = (phys - front_offset) if phys else None
    print(f"{key:9s} physical p.{str(phys):>3} | visible p.{str(visible):>3} | {title}")
print("Front matter physical pages (cover + numbered front matter):", front_offset)
print("Main content (cover through sec-10) ends at physical page:", found.get("sec-10"),
      "| visible Arabic page:", (found["sec-10"] - front_offset) if "sec-10" in found else None)
print("References start physical page:", found.get("sec-11"), "| visible:", (found.get("sec-11") - front_offset) if "sec-11" in found else None)
print("Appendix start physical page:", found.get("sec-12"), "| visible:", (found.get("sec-12") - front_offset) if "sec-12" in found else None)

if "--patch" in sys.argv and len(sys.argv) > 3:
    html_path = sys.argv[3]
    html = open(html_path, encoding="utf-8").read()
    for key, phys in found.items():
        visible = phys - front_offset
        html = re.sub(
            rf'(<span class="toc-page" data-target="{re.escape(key)}">)[^<]*(</span>)',
            rf"\g<1>{visible}\g<2>",
            html,
        )
    open(html_path, "w", encoding="utf-8").write(html)
    print("Patched TOC visible page numbers in", html_path)
