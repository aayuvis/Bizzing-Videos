/* Bizzing Hive Studio: the shared bits. No server, no tracking. Sign-ins live in memory only. */
"use strict";
const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const { data, aria, ...p } = props, e = Object.assign(document.createElement(tag), p); for (const k in data) e.dataset[k] = data[k]; for (const k in aria) e.setAttribute("aria-" + k, aria[k]); e.append(...kids.filter((x) => x !== null && x !== undefined && x !== false)); return e; };
const keep = {
  get: (k) => { try { return localStorage.getItem("bizzing-hub-" + k) ?? ""; } catch { return ""; } }, set: (k, v) => { try { localStorage.setItem("bizzing-hub-" + k, v); } catch { /* private window */ } },
  json: (k) => { try { return JSON.parse(keep.get(k) || "{}"); } catch { return {}; } }, put: (k, v) => keep.set(k, JSON.stringify(v)),
};
let timer; const hush = () => { $("say").textContent = ""; };
const say = (t, stay) => { $("say").textContent = t; $("say").className = stay ? "stay" : ""; $("say").onclick = hush; clearTimeout(timer); if (!stay) timer = setTimeout(hush, 8000); }, oops = (e) => say(e.message ?? e, true);   // a problem stays until you tap it
const pad = (n) => String(n).padStart(2, "0"), ymd = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const when = (d) => new Date(d).toLocaleString("en-US", { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
const length = (s) => (s ? `${Math.floor(s / 60)}:${pad(Math.round(s) % 60)}` : ""), count = (n, w = "video") => `${n} ${w}${n === 1 ? "" : "s"}`;
const same = (t) => (t ?? "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
const copy = (t, done = "Copied") => navigator.clipboard.writeText(t).then(() => say(done), () => say("Your browser didn’t let the page copy. Select the text and copy it."));
const link = (href, text, cls = "b") => el("a", { className: cls, href, target: "_blank", rel: "noopener", textContent: text });
const nap = (ms) => new Promise((r) => setTimeout(r, ms));

/** One request with progress. Rejects with {status, text}, so each service can explain itself in plain words. */
function http(method, url, { headers = {}, body = null, onPct } = {}) {
  return new Promise((ok, no) => {
    const x = new XMLHttpRequest(); x.open(method, url); for (const k in headers) x.setRequestHeader(k, headers[k]);
    if (onPct) x.upload.onprogress = (e) => e.lengthComputable && onPct(e.loaded);
    x.onload = () => (x.status < 300 || x.status === 308 ? ok(x) : no({ status: x.status, text: x.responseText })); x.onerror = () => no({ status: 0, text: "" }); x.send(body);
  });
}
