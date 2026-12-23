// Renders report.html to PDF using the locally installed Chrome via puppeteer-core.
// Two PDFs are produced so the KLTN-style double-border covers can use full A4
// geometry with no page margins, while the body uses KLTN text margins:
//   cover.pdf : two cover pages (margin 0, padding 25/15/25/25 mm)
//   body.pdf  : TOC + sections + references + appendix (margins 22/24/30/20 mm)
// Then merge_pdf.py merges them into the output draft (no page numbers yet;
// run add_page_numbers.py afterwards).
const path = require("path");
const { execFileSync } = require("child_process");
const puppeteer = require(path.join(__dirname, "..", "bot", "node_modules", "puppeteer-core"));

const CHROME = process.env.CHROME_PATH || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const OUT = process.argv[2] || path.join(__dirname, "report_draft.pdf");
const HTML = path.join(__dirname, "report.html");
const COVER = path.join(__dirname, "_cover.pdf");
const BODY = path.join(__dirname, "_body.pdf");

(async () => {
    const browser = await puppeteer.launch({
        executablePath: CHROME,
        headless: true,
        args: ["--allow-file-access-from-files", "--no-first-run", "--no-default-browser-check"],
    });
    const url = "file:///" + HTML.replace(/\\/g, "/");

    // 1) Cover pages only, full A4, zero margins.
    let page = await browser.newPage();
    await page.goto(url, { waitUntil: "networkidle0" });
    await page.addStyleTag({ content: "body > *:not(.cover){display:none !important;} html,body{margin:0 !important;padding:0 !important;}" });
    await page.pdf({
        path: COVER,
        format: "A4",
        printBackground: true,
        displayHeaderFooter: false,
        margin: { top: "0mm", bottom: "0mm", left: "0mm", right: "0mm" },
    });
    await page.close();

    // 2) Body only (TOC, sections, references, appendix) with KLTN margins.
    page = await browser.newPage();
    await page.goto(url, { waitUntil: "networkidle0" });
    await page.addStyleTag({ content: ".cover{display:none !important;}" });
    const imgInfo = await page.evaluate(() => Array.from(document.images).map((i) => ({ src: i.getAttribute("src"), ok: i.complete && i.naturalWidth > 0 })));
    const broken = imgInfo.filter((x) => !x.ok && !x.src.includes("logo"));
    if (broken.length) console.log("WARNING broken images:", broken);
    await page.pdf({
        path: BODY,
        format: "A4",
        printBackground: true,
        displayHeaderFooter: false,
        margin: { top: "22mm", bottom: "24mm", left: "30mm", right: "20mm" },
    });
    await browser.close();

    // 3) Merge covers + body into the requested output.
    execFileSync("python", [path.join(__dirname, "merge_pdf.py"), COVER, BODY, OUT], { stdio: "inherit" });
    console.log("PDF written to", OUT);
})().catch((e) => {
    console.error(e);
    process.exit(1);
});
