// Minimal local exfiltration collector (stands in for webhook.site in the archive writeup).
// Listens on 127.0.0.1:9090, records every request in memory and in a log file.
const http = require("http");
const fs = require("fs");
const path = require("path");
const { URL } = require("url");

const PORT = parseInt(process.env.COLLECTOR_PORT || "9090", 10);
const LOG = process.env.COLLECTOR_LOG || path.join(__dirname, "..", "evidence", "logs", "collector.log");
const events = [];

function log(line) {
    fs.mkdirSync(path.dirname(LOG), { recursive: true });
    fs.appendFileSync(LOG, line + "\n");
    console.log(line);
}

const server = http.createServer((req, res) => {
    const u = new URL(req.url, `http://${req.headers.host}`);
    if (u.pathname === "/__events") {
        res.writeHead(200, { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" });
        res.end(JSON.stringify(events));
        return;
    }
    if (u.pathname === "/__clear") {
        events.length = 0;
        res.writeHead(200, { "Content-Type": "text/plain" });
        res.end("cleared");
        return;
    }
    const ts = new Date().toISOString();
    const entry = {
        ts,
        method: req.method,
        path: u.pathname,
        query: Object.fromEntries(u.searchParams.entries()),
        headers: req.headers,
    };
    events.push(entry);
    log(`[${ts}] ${req.method} ${u.pathname}${u.search} | ua=${req.headers["user-agent"] || ""} | origin=${req.headers["origin"] || ""}`);
    // Return an empty 1x1 GIF-ish 204 so fetch/no-cors or img usage both succeed quietly.
    res.writeHead(204, { "Access-Control-Allow-Origin": "*", "Cache-Control": "no-store" });
    res.end();
});

server.listen(PORT, "127.0.0.1", () => {
    console.log(`Collector listening on http://127.0.0.1:${PORT}`);
});
