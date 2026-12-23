// LA CTF 2023 - california-state-police: hardened local variants for defence tests.
// Controlled by env FIX_MODE:
//   csp    -> CSP middleware registered BEFORE all routes (so /flag responses carry CSP),
//             reports still store raw HTML (simulates fixing only the middleware order).
//   escape -> reports are HTML-escaped before storage (fixes the stored XSS);
//             CSP stays in its original (late) position to test that vector separately.
//   both   -> both fixes + stricter CSP without 'unsafe-inline' (recommended defence in depth).
const express = require("express");
const path = require("path");
const { v4: uuid } = require("uuid");
const cookieParser = require("cookie-parser");

const flag = process.env.FLAG;
const port = parseInt(process.env.PORT) || 8080;
const adminpw = process.env.ADMINPW || "placeholder";
const mode = process.env.FIX_MODE || "both";

const app = express();
const reports = new Map();

function escapeHtml(s) {
    return s
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

let cleanup = [];

setInterval(() => {
    const now = Date.now();
    let i = cleanup.findIndex(x => now < x[1]);
    if (i === -1) {
        i = cleanup.length;
    }
    for (let j = 0; j < i; j ++) {
        reports.delete(cleanup[j][0]);
    }
    cleanup = cleanup.slice(i);
}, 1000 * 60);

app.use(cookieParser());
app.use(express.urlencoded({ extended: false }));

const cspMiddleware = (req, res, next) => {
    // In "both" mode we also drop 'unsafe-inline' because no inline script is needed.
    const policy = mode === "both"
        ? "default-src 'none'; script-src 'none'"
        : "default-src 'none'; script-src 'unsafe-inline'";
    res.set("Content-Security-Policy", policy);
    next();
};

// FIX: apply CSP globally before every route (the original registered it after /flag).
if (mode === "csp" || mode === "both") {
    app.use(cspMiddleware);
}

app.get("/flag", (req, res) => {
    res.status(400).send("you have to POST the flag this time >:)");
});

app.post("/flag", (req, res) => {
    if (req.cookies.adminpw === adminpw) {
        res.send(flag);
    } else {
        res.status(400).send("no hacking allowed");
    }
});

if (mode === "escape") {
    app.use(cspMiddleware);
}

app.post("/report", (req, res) => {
    res.type("text/plain");
    let crime = req.body.crime;
    if (typeof crime !== "string") {
        res.status(400).send("no crime provided");
        return;
    }
    if (crime.length > 2048) {
        res.status(400).send("our servers aren't good enough to handle that");
        return;
    }
    // FIX: neutralise HTML before storing/rendering.
    if (mode === "escape" || mode === "both") {
        crime = escapeHtml(crime);
    }
    const id = uuid();
    reports.set(id, crime);
    cleanup.push([id, Date.now() + 1000 * 60 * 60 * 3]);
    res.redirect("/report/" + id);
});

app.get("/report/:id", (req, res) => {
    if (reports.has(req.params.id)) {
        res.type("text/html").send(reports.get(req.params.id));
    } else {
        res.type("text/plain").status(400).send("report doesn't exist");
    }
});

app.get("/", (req, res) => {
    res.sendFile(path.join(__dirname, "index.html"));
});

app.listen(port, () => {
    console.log(`Listening on port ${port} (HARDENED mode=${mode})`);
});
