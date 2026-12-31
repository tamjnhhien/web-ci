// Mở bản build y như trên GitHub Pages (nằm dưới /ten-repo/) rồi kiểm những lỗi hay gặp nhất.
// node smoke.mjs <dist> <ten-repo> [budget KB]
import http from "node:http"; import fs from "node:fs"; import path from "node:path";
import { chromium } from "playwright"; import { AxeBuilder } from "@axe-core/playwright";
const [dist, repo, budget = "3000"] = process.argv.slice(2), root = path.resolve(dist), base = `/${repo}/`;
const TYPE = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".woff2": "font/woff2" };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(new URL(q.url, "http://x").pathname);
  let f = u.startsWith(base) ? path.resolve(root, "./" + u.slice(base.length)) : "";
  if (f && (f === root || f.startsWith(root + path.sep)) && fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
  if (!f || !f.startsWith(root + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "content-type": TYPE[path.extname(f)] ?? "application/octet-stream" }); fs.createReadStream(f).pipe(r);
});
await new Promise(ok => srv.listen(0, "127.0.0.1", ok));
const url = `http://127.0.0.1:${srv.address().port}${base}`, fail = [];
const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
for (const [name, width] of [["điện thoại 360px", 360], ["máy tính 1280px", 1280]]) {
  const ctx = await b.newContext({ viewport: { width, height: 800 } }), p = await ctx.newPage(); let bytes = 0; const jobs = [];
  p.on("pageerror", e => fail.push(`${name}: lỗi JavaScript: ${e.message}`));
  p.on("response", r => { if (r.status() >= 400 && !r.url().endsWith("/favicon.ico")) fail.push(`${name}: ${r.status()} ${r.url()}`); jobs.push(r.body().then(x => { bytes += x.length }, () => {})) });
  await p.goto(url, { waitUntil: "load" }); await p.waitForTimeout(800); await Promise.all(jobs);
  const over = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (over > 1) fail.push(`${name}: trang tràn ngang ${over}px`);
  if (!(await p.locator("h1").count())) fail.push(`${name}: không có h1`);
  if (bytes / 1024 > +budget) fail.push(`${name}: tải ${Math.round(bytes / 1024)} KB, quá mức ${budget} KB`);
  for (const v of (await new AxeBuilder({ page: p }).analyze()).violations.filter(v => ["serious", "critical"].includes(v.impact)))
    fail.push(`${name}: ${v.id}: ${v.help} (${v.nodes[0].target})`);
  await p.screenshot({ path: `smoke-${width}.png` }); console.log(`${name}: ${Math.round(bytes / 1024)} KB`); await ctx.close();
}
await b.close(); srv.close();
if (fail.length) { console.error("\n✗ " + [...new Set(fail)].join("\n✗ ")); process.exit(1) } console.log("✓ Qua hết");
