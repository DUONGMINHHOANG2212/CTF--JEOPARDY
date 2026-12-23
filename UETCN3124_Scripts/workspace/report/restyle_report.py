#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Restyle the CTF report to follow the KLTN-LeTheHien.pdf visual style:
- Times New Roman serif throughout, black text (blue only in the UET logo)
- KLTN-style double-border cover and second information page with logo
- KLTN-style "Mục lục" page (bold top-level entries, dotted leaders for subsections)
- No first-person pronouns ("em", "tôi"); student name / ID filled in.
Re-run from a clean report_old.html backup if needed.
"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
src = (HERE / "report_old.html").read_text(encoding="utf-8")
marker = "<!-- ================= MAIN CONTENT ================= -->"
tail = src[src.index(marker):]

# ---------- 1. Wording: remove first-person pronouns ----------
replacements = [
    ("Em lợi dụng tính khả biến của chế độ CTR để sửa bit trong ciphertext, thay trường",
     "Đồ án lợi dụng tính khả biến của chế độ CTR để sửa bit trong ciphertext, thay trường"),
    ("Em cũng xây dựng các biến thể bản vá để kiểm chứng phòng thủ",
     "Đồ án cũng xây dựng các biến thể bản vá để kiểm chứng phòng thủ"),
    ("Trong các nhóm chủ đề được gợi ý, em chọn <b>Khai thác ứng dụng Web (Web Security)</b>",
     "Trong các nhóm chủ đề được gợi ý, chủ đề được chọn là <b>Khai thác ứng dụng Web (Web Security)</b>"),
    ("Em tải mã nguồn hai challenge từ kho", "Mã nguồn hai challenge được tải từ kho"),
    ("em dùng Docker Linux để giữ nguyên code gốc", "môi trường Docker Linux được sử dụng để giữ nguyên code gốc"),
    ("trước khi bypass, em tiêm một payload", "trước khi bypass, một payload được tiêm"),
    ("em chuyển sang lắng nghe ở cấp <code>BrowserContext</code>",
     "đã chuyển sang lắng nghe ở cấp <code>BrowserContext</code>"),
    ("trong môi trường cục bộ em chờ thêm khoảng 2,5 giây sau <code>waitForNetworkIdle</code>",
     "trong môi trường cục bộ thời gian chờ được tăng thêm khoảng 2,5 giây sau <code>waitForNetworkIdle</code>"),
    ("Em xây dựng các biến thể bản vá và chạy lại đúng các script khai thác",
     "Các biến thể bản vá được xây dựng và chạy lại đúng các script khai thác"),
    ("script của em được viết lại", "script trong đồ án được viết lại"),
    ("Phần đóng góp chủ động của em nằm ở bộ công cụ", "Phần đóng góp chủ động của đồ án nằm ở bộ công cụ"),
    ("Với california-state-police, em học được rằng", "Với california-state-police, bài học rút ra là"),
    ("Với <code>zero-trust</code>, em chứng minh được", "Với <code>zero-trust</code>, đồ án đã chứng minh được"),
    ("Với <code>california-state-police</code>, em kết hợp stored XSS",
     "Với <code>california-state-police</code>, đồ án kết hợp stored XSS"),
    ("<code>MSSV_UETCN3124_CTF_Report.pdf</code> (hoặc <code>UETCN3124_CTF_Report.pdf</code> nếu chưa điền MSSV)",
     "<code>22028186_UETCN3124_CTF_Report.pdf</code> (bản sao hiện có tên <code>UETCN3124_CTF_Report.pdf</code>)"),
    ("Đồ án lợi dụng tính khả biến", "Báo cáo lợi dụng tính khả biến"),
    ("Đồ án cũng xây dựng các biến thể bản vá", "Báo cáo cũng xây dựng các biến thể bản vá"),
    ("Theo hướng dẫn đồ án thực hành CTF Jeopardy của học phần UET.CN3124 [5]",
     "Theo tài liệu hướng dẫn thực hành CTF Jeopardy của học phần UET.CN3124 [5]"),
    ("Mục tiêu của đồ án:", "Mục tiêu của báo cáo:"),
    ("script trong đồ án được viết lại", "script trong báo cáo được viết lại"),
    ("Phần đóng góp chủ động của đồ án", "Phần đóng góp chủ động của báo cáo"),
    ("Điểm mạnh:</b> đồ án đã đi đủ vòng", "Điểm mạnh:</b> báo cáo đã đi đủ vòng"),
    ("Đồ án đã hoàn thành", "Báo cáo đã hoàn thành"),
    ("đồ án đã chứng minh được", "báo cáo đã chứng minh được"),
    ("đồ án kết hợp stored XSS", "báo cáo kết hợp stored XSS"),
    ("Mô tả bài tập lớn / Đồ án thực hành – Học phần UET.CN3124",
     "Mô tả bài tập lớn – Học phần UET.CN3124"),
    ("Đối chiếu sản phẩm với yêu cầu nội dung của đồ án.", "Đối chiếu sản phẩm với yêu cầu nội dung của đề bài."),
    ("Yêu cầu của đồ án [5]", "Yêu cầu của đề bài [5]"),
    ('<p class="sig">— Hết báo cáo —</p>', ""),
    ("vì kiến thức về xác thực, session/token, XSS và CSP liên hệ trực tiếp với nội dung an toàn ứng dụng web của môn học, đồng thời có thể tái hiện hoàn toàn cục bộ bằng mã nguồn công khai.",
     "vì kiến thức về xác thực, session/token, XSS và CSP liên hệ trực tiếp với nội dung an toàn ứng dụng web của môn học."),
    ("8. Phần tùy biến hoặc mở rộng của sinh viên", "8. Mở rộng"),
    ("9. Đánh giá, hạn chế và bài học rút ra", "9. Đánh giá"),
    ("Tùy biến / mở rộng", "Mở rộng"),
    ("<tr><td>Công cụ khác</td><td>curl, PyMuPDF, Git</td><td>Kiểm tra header, đếm trang PDF, tải mã nguồn</td></tr>",
     "<tr><td>Công cụ khác</td><td>curl, Git</td><td>Kiểm tra header, tải mã nguồn</td></tr>"),
    ("└─ report/                       # report.html, build_report.js và PDF nguồn</pre>",
     "└─ report/                       # report.html, assets/logo.jpeg, build_report.js, merge_pdf.py,\n"
     "                                # analyze_pdf.py, add_page_numbers.py, restyle_report.py, PDF nguồn</pre>"),
    ("# 5) Thu thập header, ảnh chụp và xuất PDF báo cáo\n"
     "python workspace/scripts/check_headers.py\n"
     "cd workspace/bot; node capture-screens.js; cd ../..\n"
     "node workspace/report/build_report.js</pre>",
     "# 5) Thu thập header, ảnh chụp và xuất PDF báo cáo theo style KLTN\n"
     "python workspace/scripts/check_headers.py\n"
     "cd workspace/bot; node capture-screens.js; cd ../..\n"
     "node workspace/report/build_report.js workspace/report/report_draft.pdf\n"
     "python workspace/report/analyze_pdf.py workspace/report/report_draft.pdf --patch workspace/report/report.html\n"
     "node workspace/report/build_report.js workspace/report/report_draft.pdf\n"
     "python workspace/report/add_page_numbers.py workspace/report/report_draft.pdf UETCN3124_CTF_Report.pdf 4</pre>"),
]
for old, new in replacements:
    if old not in tail:
        print("WARNING replacement not found:", old[:70])
    tail = tail.replace(old, new)

# Add ids to 7.x subsection headings so they can appear in the TOC
for n in ("7.1", "7.2", "7.3"):
    tail = tail.replace(f'<h2 class="sub">{n}.', f'<h2 class="sub" id="sec-{n.replace(".", "-")}">{n}.')

# ---------- 2. Move table captions above tables (KLTN convention) ----------
cap_pat = re.compile(r'(<table>.*?</table>)\s*(<div class="caption">Bảng.*?</div>)', re.S)
tail, n_swapped = cap_pat.subn(lambda m: m.group(2) + "\n  " + m.group(1), tail)
print("table captions moved above tables:", n_swapped)

# Explicit column widths (percent) so fixed-layout tables read like KLTN tables.
COL_WIDTHS = {
    "Bảng 1.": [22, 28, 51],
    "Bảng 2.": [22, 33, 46],
    "Bảng 3.": [16, 27, 58],
    "Bảng 4.": [17, 10, 36, 37],
    "Bảng 5.": [30, 22, 24, 24],
    "Bảng 6.": [20, 38, 42],
    "Bảng 7.": [17, 29, 29, 25],
    "Bảng D.1.": [36, 64],
}


def add_colgroup(m):
    cap, table = m.group(1), m.group(2)
    plain = re.sub(r"<[^>]+>", "", cap).replace("&nbsp;", " ")
    key = plain.replace("<div class=\"caption\">", "").strip()[:12]
    widths = None
    for k, w in COL_WIDTHS.items():
        if plain.strip().startswith(k) or key.startswith(k):
            widths = w
            break
    if not widths:
        print("WARNING no col widths for caption:", plain[:80])
        return m.group(0)
    cols = "".join(f'<col style="width:{w}%">' for w in widths)
    table = table.replace("<table>", f"<table><colgroup>{cols}</colgroup>", 1)
    return cap + "\n  " + table


tbl_pat = re.compile(r'(<div class="caption">Bảng.*?</div>)\s*(<table>.*?</table>)', re.S)
tail, n_cols = tbl_pat.subn(add_colgroup, tail)
print("colgroups added:", n_cols)

# ---------- 3. New KLTN-style head + cover + info page + TOC ----------
head = r'''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Báo cáo đồ án thực hành CTF - UET.CN3124</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: #fff; }
  body {
    font-family: "Times New Roman", Times, serif;
    font-size: 11pt;
    line-height: 1.32;
    color: #000;
  }
  p { margin: 0 0 5px 0; text-align: justify; }
  ul, ol { margin: 2px 0 6px 0; padding-left: 20px; }
  li { margin-bottom: 2px; text-align: justify; }
  b, strong { font-weight: bold; }
  h1, h2, h3 { color: #000; margin: 0; line-height: 1.25; font-family: "Times New Roman", Times, serif; }
  h1.sec { font-size: 16pt; font-weight: bold; margin: 11px 0 6px 0; padding: 0; border: none; page-break-after: avoid; text-align: left; }
  h2.sub { font-size: 12.6pt; font-weight: bold; margin: 10px 0 4px 0; page-break-after: avoid; }
  h3.subsub { font-size: 11.4pt; font-weight: bold; margin: 8px 0 3px 0; page-break-after: avoid; }
  code { font-family: Consolas, "Courier New", monospace; font-size: 8.7pt; background: #f2f2f2; color: #000; padding: 0 2px; }
  pre {
    font-family: Consolas, "Courier New", monospace;
    font-size: 7.8pt;
    line-height: 1.26;
    color: #000;
    background: #f7f7f7;
    border: 0.6pt solid #8c8c8c;
    padding: 5px 7px;
    margin: 4px 0 7px 0;
    white-space: pre-wrap;
    word-break: break-word;
    page-break-inside: avoid;
  }
  a { color: #0b3d77; text-decoration: none; }
  .small { font-size: 9.2pt; color: #000; }
  .caption { font-size: 9.5pt; color: #000; text-align: center; margin: 2px 0 7px 0; font-style: normal; page-break-after: avoid; break-after: avoid; }
  .callout { background: #f7f7f7; border: 0.6pt solid #8c8c8c; padding: 6px 9px; margin: 5px 0 8px 0; font-size: 9.8pt; page-break-inside: avoid; }
  table { width: 100%; table-layout: fixed; border-collapse: collapse; margin: 3px 0 6px 0; font-size: 9pt; font-family: "Times New Roman", Times, serif; page-break-inside: avoid; }
  th, td { border: 0.6pt solid #000; padding: 3px 5px; vertical-align: top; text-align: left; background: #fff !important; overflow-wrap: anywhere; word-break: break-word; }
  th { font-weight: bold; text-align: center; }
  code { overflow-wrap: anywhere; word-break: break-word; }
  figure { margin: 5px 0 7px 0; page-break-inside: avoid; text-align: center; }
  figure img { max-width: 100%; }
  .fig-row { display: flex; gap: 8px; justify-content: center; align-items: flex-start; }
  .fig-row figure { flex: 1; margin: 2px 0 4px 0; }
  .shot-crop { overflow: hidden; border: 0.6pt solid #666; margin: 0 auto; background: #fff; }
  .shot-crop img { display: block; width: 100%; height: auto; }
  .page-break { page-break-before: always; break-before: page; }
  .keep { page-break-inside: avoid; }

  /* KLTN-style double-border cover pages: rendered separately on a full A4 page
     (padding 25mm/15mm/25mm/25mm puts the double border exactly at x=25..195mm,
     y=25..272mm, matching KLTN-LeTheHien.pdf). */
  .cover { width: 210mm; height: 297mm; padding: 25mm 15mm 25mm 25mm; margin: 0; page-break-after: always; break-after: page; }
  .cover-frame { width: 100%; height: 100%; border: 2.6pt solid #000; padding: 2.8pt; }
  .cover-inner {
    height: 100%;
    border: 0.9pt solid #000;
    padding: 7mm 12mm 0 12mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }
  .cover .uni { font-size: 13pt; font-weight: bold; line-height: 1.32; letter-spacing: 0.2px; }
  .cover .logo { width: 32mm; height: 32mm; margin-top: 7.5mm; object-fit: contain; border: none; }
  .cover .author { font-size: 13pt; margin-top: 5mm; }
  .cover .cover-title { font-size: 15.5pt; font-weight: bold; line-height: 1.36; margin: 14mm 5mm 0 5mm; }
  .cover .cover-type { font-size: 13pt; font-weight: bold; margin-top: 17mm; }
  .cover .cover-major { font-size: 13pt; margin-top: 6px; }
  .cover .cover-extra { font-size: 12.5pt; margin-top: 11mm; line-height: 1.6; }
  .cover .cover-bottom { margin-top: auto; margin-bottom: 14mm; font-size: 13pt; font-weight: bold; }

  /* KLTN-style table of contents */
  .toc-page { color: #000; }
  .toc-title { font-size: 30pt; font-weight: bold; margin: 3mm 0 11mm 0; line-height: 1.1; }
  .toc-list { margin: 0; }
  .toc-item { display: flex; align-items: baseline; font-size: 12pt; line-height: 1.24; margin: 6px 0; color: #000; }
  .toc-item.top { font-weight: bold; margin-top: 8px; }
  .toc-item.sub { margin-left: 18px; font-weight: normal; margin-top: 4px; margin-bottom: 4px; font-size: 11.8pt; }
  .toc-item .t { white-space: nowrap; }
  .toc-item .dots { flex: 1; border-bottom: 1px dotted #000; margin: 0 5px; transform: translateY(-3px); min-width: 12px; }
  .toc-item.top .dots { border-bottom: none; }
  .toc-item .toc-page { min-width: 22px; text-align: right; white-space: nowrap; }

  .refs p { font-size: 10pt; line-height: 1.27; padding-left: 22px; text-indent: -22px; margin-bottom: 4px; text-align: left; }
  .sig { margin-top: 8mm; font-size: 10pt; color: #000; }
</style>
</head>
<body>

<!-- ================= COVER ================= -->
<section class="cover">
  <div class="cover-frame">
    <div class="cover-inner">
      <div class="uni">ĐẠI HỌC QUỐC GIA HÀ NỘI<br>TRƯỜNG ĐẠI HỌC CÔNG NGHỆ</div>
      <img class="logo" src="assets/logo.jpeg" alt="Logo Trường Đại học Công nghệ">
      <div class="author">Đường Minh Hoàng</div>
      <div class="cover-title">KHAI THÁC ỨNG DỤNG WEB QUA HAI CHALLENGE LA CTF 2023: ZERO-TRUST VÀ CALIFORNIA-STATE-POLICE</div>
      <div class="cover-type">BÁO CÁO ĐỒ ÁN THỰC HÀNH CTF JEOPARDY</div>
      <div class="cover-major">Học phần: UET.CN3124 – An toàn và an ninh mạng</div>
      <div class="cover-bottom">HÀ NỘI - 2026</div>
    </div>
  </div>
</section>

<!-- ================= INFO PAGE (KLTN second title-page style) ================= -->
<section class="cover">
  <div class="cover-frame">
    <div class="cover-inner">
      <div class="uni">ĐẠI HỌC QUỐC GIA HÀ NỘI<br>TRƯỜNG ĐẠI HỌC CÔNG NGHỆ</div>
      <img class="logo" src="assets/logo.jpeg" alt="Logo Trường Đại học Công nghệ">
      <div class="author">Đường Minh Hoàng</div>
      <div class="cover-title">KHAI THÁC ỨNG DỤNG WEB QUA HAI CHALLENGE LA CTF 2023: ZERO-TRUST VÀ CALIFORNIA-STATE-POLICE</div>
      <div class="cover-type">BÁO CÁO ĐỒ ÁN THỰC HÀNH CTF JEOPARDY</div>
      <div class="cover-major">Học phần: UET.CN3124 – An toàn và an ninh mạng</div>
      <div class="cover-extra">
        <div>Mã sinh viên: 22028186</div>
        <div>Chủ đề CTF: Khai thác ứng dụng Web (Web Security)</div>
      </div>
      <div class="cover-bottom">HÀ NỘI - 2026</div>
    </div>
  </div>
</section>

<!-- ================= TABLE OF CONTENTS ================= -->
<section id="sec-toc" class="toc-page">
  <h1 class="toc-title">Mục lục</h1>
  <div class="toc-list">
    <div class="toc-item top"><span class="t">Thông tin đồ án</span><span class="dots"></span><span class="toc-page">i</span></div>
    <div class="toc-item top"><span class="t">Mục lục</span><span class="dots"></span><span class="toc-page">ii</span></div>
    <div class="toc-item top"><span class="t">1. Tóm tắt</span><span class="dots"></span><span class="toc-page" data-target="sec-1">__</span></div>
    <div class="toc-item top"><span class="t">2. Giới thiệu đề tài và mục tiêu</span><span class="dots"></span><span class="toc-page" data-target="sec-2">__</span></div>
    <div class="toc-item top"><span class="t">3. Bối cảnh challenge và kiến thức nền liên quan</span><span class="dots"></span><span class="toc-page" data-target="sec-3">__</span></div>
    <div class="toc-item sub"><span class="t">3.1. Challenge zero-trust</span><span class="dots"></span><span class="toc-page" data-target="sec-3-1">__</span></div>
    <div class="toc-item sub"><span class="t">3.2. Challenge california-state-police</span><span class="dots"></span><span class="toc-page" data-target="sec-3-2">__</span></div>
    <div class="toc-item top"><span class="t">4. Môi trường thực nghiệm và công cụ sử dụng</span><span class="dots"></span><span class="toc-page" data-target="sec-4">__</span></div>
    <div class="toc-item top"><span class="t">5. Quy trình thực hiện từng bước</span><span class="dots"></span><span class="toc-page" data-target="sec-5">__</span></div>
    <div class="toc-item sub"><span class="t">5.1. Tái hiện môi trường bằng Docker</span><span class="dots"></span><span class="toc-page" data-target="sec-5-1">__</span></div>
    <div class="toc-item sub"><span class="t">5.2. Khai thác zero-trust</span><span class="dots"></span><span class="toc-page" data-target="sec-5-2">__</span></div>
    <div class="toc-item sub"><span class="t">5.3. Khai thác california-state-police</span><span class="dots"></span><span class="toc-page" data-target="sec-5-3">__</span></div>
    <div class="toc-item top"><span class="t">6. Kết quả thu được</span><span class="dots"></span><span class="toc-page" data-target="sec-6">__</span></div>
    <div class="toc-item top"><span class="t">7. Phân tích kỹ thuật và phân tích phòng thủ</span><span class="dots"></span><span class="toc-page" data-target="sec-7">__</span></div>
    <div class="toc-item sub"><span class="t">7.1. Vì sao lời giải hoạt động và điều kiện thành công</span><span class="dots"></span><span class="toc-page" data-target="sec-7-1">__</span></div>
    <div class="toc-item sub"><span class="t">7.2. Biện pháp phòng thủ và dấu hiệu phát hiện</span><span class="dots"></span><span class="toc-page" data-target="sec-7-2">__</span></div>
    <div class="toc-item sub"><span class="t">7.3. Kiểm chứng bản vá và so sánh phương án</span><span class="dots"></span><span class="toc-page" data-target="sec-7-3">__</span></div>
    <div class="toc-item top"><span class="t">8. Phần tùy biến hoặc mở rộng của sinh viên</span><span class="dots"></span><span class="toc-page" data-target="sec-8">__</span></div>
    <div class="toc-item top"><span class="t">9. Đánh giá, hạn chế và bài học rút ra</span><span class="dots"></span><span class="toc-page" data-target="sec-9">__</span></div>
    <div class="toc-item top"><span class="t">10. Kết luận</span><span class="dots"></span><span class="toc-page" data-target="sec-10">__</span></div>
    <div class="toc-item top"><span class="t">11. Tài liệu tham khảo</span><span class="dots"></span><span class="toc-page" data-target="sec-11">__</span></div>
    <div class="toc-item top"><span class="t">12. Phụ lục</span><span class="dots"></span><span class="toc-page" data-target="sec-12">__</span></div>
  </div>
</section>

'''
out = head + tail
# Global wording / typography clean-ups requested for the final PDF:
out = out.replace("Báo cáo đồ án thực hành", "Báo cáo thực hành")
out = out.replace("BÁO CÁO ĐỒ ÁN THỰC HÀNH CTF JEOPARDY", "BÁO CÁO THỰC HÀNH CTF JEOPARDY")
out = out.replace("Thông tin đồ án", "Thông tin báo cáo")
out = out.replace("8. Phần tùy biến hoặc mở rộng của sinh viên", "8. Mở rộng")
out = out.replace("9. Đánh giá, hạn chế và bài học rút ra", "9. Đánh giá")
# Replace typographic en/em dashes with a single hyphen in prose (CLI flags like
# --url / --name inside command snippets are kept intact because they are syntax).
out = out.replace("\u2013", "-").replace("\u2014", "-")
(HERE / "report.html").write_text(out, encoding="utf-8")
print("report.html written; length", len(out))
# Sanity check for leftover pronouns
for m in re.finditer(r'\b(em|tôi)\b', out, re.I):
    s = max(0, m.start() - 50); e = min(len(out), m.end() + 50)
    print("PRONOUN LEFT:", re.sub(r'<[^>]+>', '', out[s:e]).replace('\n', ' '))
