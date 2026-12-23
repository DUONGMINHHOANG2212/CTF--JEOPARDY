// Transparent HTTP logging reverse proxy used only for evidence capture.
// Listens on 127.0.0.1:8086 and forwards to 127.0.0.1:8081 (california-state-police).
// Logs every request/response pair, including those made by the popup window.
const http = require("http");
const fs = require("fs");
const path = require("path");

const LISTEN_PORT = parseInt(process.env.PROXY_PORT || "8086", 10);
const TARGET_HOST = process.env.TARGET_HOST || "127.0.0.1";
const TARGET_PORT = parseInt(process.env.TARGET_PORT || "8081", 10);
const LOG = process.env.PROXY_LOG || path.join(__dirname, "..", "evidence", "logs", "http-proxy.log");

function log(line) {
    const full = `[${new Date().toISOString()}] ${line}`;
    fs.mkdirSync(path.dirname(LOG), { recursive: true });
    fs.appendFileSync(LOG, full + "\n");
    console.log(full);
}

const server = http.createServer((req, res) => {
    const chunks = [];
    req.on("data", (c) => chunks.push(c));
    req.on("end", () => {
        const reqBody = Buffer.concat(chunks);
        const headers = { ...req.headers, host: `${TARGET_HOST}:${TARGET_PORT}` };
        const up = http.request(
            { host: TARGET_HOST, port: TARGET_PORT, method: req.method, path: req.url, headers },
            (upRes) => {
                const respChunks = [];
                upRes.on("data", (c) => respChunks.push(c));
                upRes.on("end", () => {
                    const respBody = Buffer.concat(respChunks);
                    const cookieNote = req.headers.cookie
                        ? req.headers.cookie.replace(/adminpw=[^;]*/g, "adminpw=<redacted>")
                        : "-";
                    const csp = upRes.headers["content-security-policy"] || "-";
                    const snippet = respBody.toString("utf8").replace(/\s+/g, " ").slice(0, 160);
                    log(
                        `${req.method} ${req.url} -> ${upRes.statusCode} | reqBody=${reqBody.length}B | ` +
                        `CSP=${csp} | Cookie=${cookieNote} | body="${snippet}"`
                    );
                    res.writeHead(upRes.statusCode, upRes.headers);
                    res.end(respBody);
                });
            }
        );
        up.on("error", (err) => {
            log(`PROXY ERROR ${req.method} ${req.url}: ${err.message}`);
            res.writeHead(502);
            res.end("proxy error");
        });
        up.end(reqBody);
    });
});

server.listen(LISTEN_PORT, "127.0.0.1", () => {
    log(`HTTP logging proxy listening on http://127.0.0.1:${LISTEN_PORT} -> ${TARGET_HOST}:${TARGET_PORT}`);
});
