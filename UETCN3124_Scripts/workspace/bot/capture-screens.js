// Captures browser screenshots for the report appendix against the local reproductions.
// Run from workspace/bot (puppeteer-core is installed there):
//   node capture-screens.js
const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const CHROME = process.env.CHROME_PATH || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const SHOTS = path.join(__dirname, "..", "evidence", "screenshots");
const COOKIE_FILE = path.join(__dirname, "..", "evidence", "zero-trust-forged-cookie.txt");
fs.mkdirSync(SHOTS, { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
    const browser = await puppeteer.launch({
        executablePath: CHROME,
        headless: true,
        args: ["--no-first-run", "--no-default-browser-check"],
        defaultViewport: { width: 1000, height: 620 },
    });

    // 1) zero-trust: fresh session -> empty pastebin
    let page = await browser.newPage();
    await page.goto("http://127.0.0.1:8080/", { waitUntil: "networkidle0" });
    await page.screenshot({ path: path.join(SHOTS, "zt-01-initial.png") });
    console.log("saved zt-01-initial.png");

    // 2) zero-trust vulnerable server with forged cookie -> /flag.txt rendered
    const forged = fs.readFileSync(COOKIE_FILE, "utf8").trim();
    await page.setCookie({
        name: "auth",
        value: encodeURIComponent(forged),
        url: "http://127.0.0.1:8080/",
    });
    await page.goto("http://127.0.0.1:8080/", { waitUntil: "networkidle0" });
    const contentVuln = await page.$eval("textarea", (el) => el.value);
    console.log("vulnerable page textarea:", JSON.stringify(contentVuln));
    await page.screenshot({ path: path.join(SHOTS, "zt-02-exploited-flag.png") });
    console.log("saved zt-02-exploited-flag.png");

    // 3) zero-trust hardened server (cipher.final()) with the same forged cookie -> rejected
    await page.deleteCookie({ name: "auth", url: "http://127.0.0.1:8080/" });
    await page.setCookie({
        name: "auth",
        value: encodeURIComponent(forged),
        url: "http://127.0.0.1:8082/",
    });
    await page.goto("http://127.0.0.1:8082/", { waitUntil: "networkidle0" });
    const contentFixed = await page.$eval("textarea", (el) => el.value);
    console.log("hardened page textarea:", JSON.stringify(contentFixed));
    await page.screenshot({ path: path.join(SHOTS, "zt-03-fixed-blocked.png") });
    console.log("saved zt-03-fixed-blocked.png");

    // 4) california-state-police home page (the "upgraded security, no CSS" page)
    const page2 = await browser.newPage();
    await page2.goto("http://127.0.0.1:8081/", { waitUntil: "networkidle0" });
    await page2.screenshot({ path: path.join(SHOTS, "csp-01-home.png") });
    console.log("saved csp-01-home.png");

    // 5) report form filled with the payload (not submitted from here)
    const payload = fs.readFileSync(path.join(__dirname, "..", "evidence", "csp-payload.txt"), "utf8");
    await page2.type("textarea[name=crime]", payload);
    await page2.screenshot({ path: path.join(SHOTS, "csp-02-report-form.png") });
    console.log("saved csp-02-report-form.png");

    await browser.close();
})().catch((e) => {
    console.error(e);
    process.exit(1);
});
