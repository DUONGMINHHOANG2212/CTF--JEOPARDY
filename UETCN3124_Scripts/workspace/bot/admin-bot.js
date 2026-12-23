// Local admin-bot emulator for LA CTF 2023 "california-state-police".
// Mirrors 2023/admin-bot/handlers/california-state-police.js, using the locally
// installed Chrome via puppeteer-core (instead of downloading Chromium in Docker).
// Sets the HttpOnly adminpw cookie, visits the reported URL, waits for network idle.
const express = require("express");
const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const PORT = parseInt(process.env.BOT_PORT || "9091", 10);
const CHROME = process.env.CHROME_PATH || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const ADMINPW = process.env.ADMINPW || "9b4b8557bda4e9a8847300e052a9c1d3";
const CHALL_DOMAIN = process.env.CHALL_CSP_DOMAIN || "127.0.0.1:8081";
const LOG = process.env.BOT_LOG || path.join(__dirname, "..", "evidence", "logs", "admin-bot.log");

fs.mkdirSync(path.dirname(LOG), { recursive: true });
function log(line) {
    const lineWithTs = `[${new Date().toISOString()}] ${line}`;
    fs.appendFileSync(LOG, lineWithTs + "\n");
    console.log(lineWithTs);
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const app = express();
app.use(express.urlencoded({ extended: false }));

let browserPromise;
async function getBrowser() {
    if (!browserPromise) {
        browserPromise = puppeteer.launch({
            executablePath: CHROME,
            headless: true,
            args: ["--disable-popup-blocking", "--no-first-run", "--no-default-browser-check"],
        });
    }
    return browserPromise;
}

app.post("/california-state-police", async (req, res) => {
    const url = req.body.url;
    if (typeof url !== "string" || !/^https?:\/\//.test(url)) {
        return res.status(400).json({ error: "Invalid URL" });
    }
    let context;
    const consoleLines = [];
    const netEvents = [];
    let portTag = "challenge";
    try {
        portTag = new URL(url).port || "80";
    } catch (_) {}
    try {
        const browser = await getBrowser();
        context = await browser.createBrowserContext();
        const page = await context.newPage();

        const attach = (p, label) => {
            p.on("console", (msg) => {
                const line = `[${label}] console.${msg.type()}: ${msg.text()}`;
                consoleLines.push(line);
                log(line);
            });
            p.on("pageerror", (err) => {
                const line = `[${label}] pageerror: ${err.message}`;
                consoleLines.push(line);
                log(line);
            });
            p.on("response", async (resp) => {
                const req = resp.request();
                if (req.isNavigationRequest() || req.method() !== "GET" || resp.url().includes("collect")) {
                    const line = `[${label}] HTTP ${resp.status()} ${req.method()} ${resp.url()}`;
                    netEvents.push(line);
                    log(line);
                }
            });
            p.on("requestfailed", (req) => {
                const line = `[${label}] REQUEST FAILED ${req.method()} ${req.url()} (${req.failure()?.errorText})`;
                netEvents.push(line);
                log(line);
            });
        };

        attach(page, "main");
        let popupCount = 0;
        const onTarget = async (target) => {
            if (target.type() !== "page") return;
            const p = await target.page();
            if (p && p !== page) {
                const n = ++popupCount;
                attach(p, "popup" + n);
                log(`Bot opened popup #${n}: ${target.url()}`);
                // Capture visual evidence of the CSP-less popup document once its script ran.
                setTimeout(async () => {
                    try {
                        const shot = path.join(
                            __dirname, "..", "evidence", "screenshots",
                            `csp-bot-popup-${portTag}-stage2-${n}.png`
                        );
                        fs.mkdirSync(path.dirname(shot), { recursive: true });
                        await p.screenshot({ path: shot });
                        log(`Saved popup screenshot: ${shot}`);
                    } catch (e) {
                        log(`Popup screenshot failed: ${e.message}`);
                    }
                }, 1200);
            }
        };
        context.on("targetcreated", onTarget);

        // Same effect as the original handler: HttpOnly adminpw cookie for the challenge domain.
        await page.setCookie({
            name: "adminpw",
            value: ADMINPW,
            domain: CHALL_DOMAIN.split(":")[0],
            path: "/",
            httpOnly: true,
            sameSite: "Lax",
        });
        log(`Bot visiting ${url}`);
        await page.goto(url, { waitUntil: "load", timeout: 8000 });
        await page.waitForNetworkIdle({ timeout: 5000 }).catch(() => {});
        // Give the popup stage a moment to finish its same-origin POST and cross-origin beacon.
        await sleep(2500);
        try {
            const mainShot = path.join(__dirname, "..", "evidence", "screenshots", `csp-bot-main-${portTag}.png`);
            await page.screenshot({ path: mainShot });
        } catch (_) {}
        res.json({ ok: true, visited: url, console: consoleLines, network: netEvents });
    } catch (err) {
        log("Bot error: " + err.message);
        res.status(500).json({ error: err.message, console: consoleLines, network: netEvents });
    } finally {
        if (context) await context.close().catch(() => {});
    }
});

app.get("/", (_req, res) => res.type("text/plain").send("local admin bot (california-state-police)"));

app.listen(PORT, "127.0.0.1", () => {
    console.log(`Local admin bot listening on http://127.0.0.1:${PORT}`);
    log(`Local admin bot listening on http://127.0.0.1:${PORT}`);
});
