// Refreshes the canvas preview's data snapshot from the live app.
// Usage: node refresh-snapshot.js <root>   (root holds project/compat.json and project/snapshot/)
// Opens the live app in headless Chromium, records every data call it makes (worker, hub, ESPN),
// writes them to <root>/project/snapshot/, and writes <root>/publish-files.json: the Artifact `files`
// map (new files, plus null for old snapshot files no longer used). Never writes to the worker: POSTs are stubbed.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const root = path.resolve(process.argv[2] || ".");
const dir = path.join(root, "project/snapshot");
fs.mkdirSync(dir, { recursive: true });
const DROP = new Set(["u", "refresh", "_", "code", "t", "ts"]);
const key = (u) => { const x = new URL(u); const q = [...x.searchParams].filter(([k]) => !DROP.has(k)).sort(); return x.host + x.pathname + (q.length ? "?" + q.map(([k, v]) => k + "=" + v).join("&") : ""); };
const name = (k, ext) => (/espncdn/.test(k) ? "logo-" : "d-") + crypto.createHash("sha1").update(k).digest("hex").slice(0, 12) + ext;
let old = {}; try { old = JSON.parse(fs.readFileSync(path.join(dir, "index.json"), "utf8")).files || {}; } catch (e) {}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 900 } });
  await p.route("**/*", (r) => { const rq = r.request(); if (rq.method() !== "GET" && !rq.url().startsWith("blob:")) return r.fulfill({ status: 200, contentType: "application/json", body: '{"ok":true}' }); return r.continue(); });
  const files = {};
  const pending = [];
  const seen = {}; // host -> {status: count}, every response, so a failed run says what the app actually called
  const errors = [];
  p.on("pageerror", (e) => errors.push("pageerror: " + String(e.message || e).slice(0, 200)));
  p.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text().slice(0, 200)); });
  p.on("requestfailed", (rq) => errors.push("failed: " + rq.url().slice(0, 150) + " " + ((rq.failure() || {}).errorText || "")));
  p.on("response", (r) => pending.push((async () => {
    const rq = r.request(), u = rq.url();
    try { const h = new URL(u).host; const st = rq.method() + " " + r.status(); (seen[h] = seen[h] || {})[st] = (seen[h][st] || 0) + 1; } catch (e) {}
    if (rq.method() !== "GET" || !/^https:/.test(u) || r.status() !== 200) return;
    const x = new URL(u);
    if (!/workers\.dev|espn|maverickhightower/.test(x.host)) return;
    if (x.pathname === "/" || /%7B/.test(u) || /\/(app|sync)$/.test(x.pathname)) return;
    const body = await r.body(); const ct = (r.headers()["content-type"] || "").split(";")[0];
    const k = key(u); const f = name(k, ct.includes("png") ? ".png" : ct.includes("csv") ? ".csv" : ".json");
    fs.writeFileSync(path.join(dir, f), body); files[k] = f;
  })().catch(() => {})));
  // The app moved to /app on 2026-12-04; "/" is now the signed-out front page (the-lineup worker/src/landing.js).
  await p.goto("https://the-lineup.cooperross399.workers.dev/app", { waitUntil: "networkidle", timeout: 120000 });
  await p.waitForTimeout(10000);
  for (const t of ["Players", "Lineups", "Results", "Bankroll", "Settings", "Golf", "NHL", "Tonight"]) {
    try { await p.getByRole("button", { name: t, exact: true }).first().click({ timeout: 3000 }); }
    catch (e) { try { await p.getByText(t, { exact: true }).first().click({ timeout: 3000 }); } catch (e2) {} }
    await p.waitForTimeout(6000);
  }
  await p.waitForTimeout(5000);
  await Promise.all(pending);
  const finalUrl = p.url(), title = await p.title().catch(() => "");
  const bodyText = await p.evaluate(() => (document.body ? document.body.innerText : "").replace(/\s+/g, " ").slice(0, 600)).catch(() => "");
  const workers = p.context().serviceWorkers().length;
  await b.close();

  // Every NHL logo, so any team on any night has one.
  const ab = "ana bos buf cgy car chi col cbj dal det edm fla la min mtl nsh nj nyi nyr ott phi pit sj sea stl tb tor utah van vgk wsh wpg".split(" ");
  for (const a of ab) {
    const k = `a.espncdn.com/i/teamlogos/nhl/500/${a}.png`; if (files[k]) continue;
    const f = name(k, ".png");
    if (old[k] === f && fs.existsSync(path.join(dir, f))) { files[k] = f; continue; }
    try { const r = await fetch("https://" + k); if (r.ok) { fs.writeFileSync(path.join(dir, f), Buffer.from(await r.arrayBuffer())); files[k] = f; } } catch (e) {}
  }
  if (Object.keys(files).filter((k) => /workers\.dev/.test(k)).length < 5) {
    console.error("Too little data recorded; not publishing.");
    console.error(`page: ${finalUrl} title: ${JSON.stringify(title)}`);
    console.error(`service workers: ${workers} page text: ${JSON.stringify(bodyText)}`);
    console.error("responses by host: " + JSON.stringify(seen));
    console.error("recorded: " + JSON.stringify(Object.keys(files)));
    for (const e of errors.slice(0, 30)) console.error(e);
    process.exit(2);
  }

  fs.writeFileSync(path.join(dir, "index.json"), JSON.stringify({ at: new Date().toISOString(), files }));
  const map = {};
  const keep = new Set(Object.values(files));
  for (const f of keep) map["project/snapshot/" + f] = "project/snapshot/" + f;
  for (const f of new Set(Object.values(old))) if (!keep.has(f)) map["project/snapshot/" + f] = null;
  // index.json goes last, so the canvas only sees the new index once every file it names is published.
  map["project/snapshot/index.json"] = "project/snapshot/index.json";
  fs.writeFileSync(path.join(root, "publish-files.json"), JSON.stringify(map));
  console.log(`recorded ${Object.keys(files).length} calls; ${Object.values(map).filter((v) => v === null).length} old files to remove`);
})();
