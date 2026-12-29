// Google and Meta, played by this file: enough of each to prove what the page really sends.
export const ID = "123-abc.apps.googleusercontent.com", APP = "123456789012345";
const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*", "access-control-expose-headers": "Location,Range" };
export const CARDS = [
  { id: "origins", subject: "film", kind: "film", title: "The First Spelling Bee Wasn’t in 1925", desc: "The story.", caption: "For parents.", tags: ["spelling bee"], sec: 511, parts: 3 },
  { id: "gladiolus", subject: "bee", kind: "short", title: "The Y that cost the title", desc: "One letter.", caption: "One letter.", tags: ["spelling"], sec: 58, parts: 1 },
  { id: "greenland", subject: "geography", kind: "short", title: "Why the map makes Greenland huge", desc: "Maps.", caption: "Maps.", tags: ["maps"], sec: 41, parts: 1 },
];
const Q = 256 * 1024;
import { createHash } from "node:crypto"; const sha = (b) => createHash("sha256").update(b).digest("hex");
export async function fake(page, o = {}) {
  const log = { yt: [], ytBytes: [], fb: [], fbBytes: [], lists: [], items: [], shelves: [], thumbs: [], made: [], saved: [], savedBytes: [], removed: [], strangers: [], second: [] }, cards = o.cards ?? CARDS, git = {}, disk = {}; let session = null, slip = o.slip ?? 0;
  const list = cards.map((c) => {
    const parts = Array.from({ length: c.parts }, (_, i) => Buffer.alloc(c.parts > 1 ? (i < c.parts - 1 ? Q * 40 : 777) : 9000, 65 + i)), whole = Buffer.concat(parts), names = parts.map((_, i) => `${c.id}-1.${i + 1}`); git[c.id + ".jpg"] = Buffer.from("/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////////////////////////wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAAA//EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AN//Z", "base64"); if (!o.cleared) parts.forEach((b, i) => { git[names[i]] = b; });
    if (o.inDrive) disk["d-" + c.id] = { id: "d-" + c.id, size: String(whole.length), sha256Checksum: sha(whole), appProperties: { hub: c.id }, b: whole };
    return { ...c, cover: c.id + ".jpg", kids: true, ai: true, size: whole.length, sha256: sha(whole), parts: o.cleared ? [] : names };
  });
  git["list.json"] = Buffer.from(JSON.stringify(list)); if (o.lose) delete git[o.lose];
  let busy = o.busy ?? 0; await page.context().route("https://api.github.com/**", (r) => { const n = new URL(r.request().url()).pathname.split("/contents/")[1]; log.second.push(n); return git[n] && !o.noSecond ? r.fulfill({ body: git[n], headers: cors }) : r.fulfill({ status: o.noSecond ? 403 : 404, body: "", headers: cors }); });
  await page.context().route("https://raw.githubusercontent.com/**", (r) => { const n = new URL(r.request().url()).pathname.split("/hub-videos/")[1]; if (/\.2$/.test(n) && busy > 0) { busy--; return r.fulfill({ status: 429, body: "", headers: cors }); } return git[n] ? r.fulfill({ body: git[n], contentType: n.endsWith(".jpg") ? "image/jpeg" : "application/octet-stream", headers: cors }) : r.fulfill({ status: 404, body: "", headers: cors }); });
  page.on("request", (r) => { if (!/^(http:\/\/localhost|blob:|data:)/.test(r.url()) && !/^https:\/\/(accounts\.google\.com|[a-z]+\.googleapis\.com|graph(-video)?\.facebook\.com|www\.facebook\.com|raw\.githubusercontent\.com|api\.github\.com)\//.test(r.url())) log.strangers.push(r.url()); });
  await page.context().route("https://accounts.google.com/**", (r) => r.fulfill({ contentType: "text/javascript", body: `window.google={accounts:{oauth2:{initTokenClient:(c)=>({requestAccessToken:()=>setTimeout(()=>${o.refuse ? "1?c.error_callback({type:'popup_closed'}):" : ""}c.callback({access_token:/drive/.test(c.scope)?"D":"Y",scope:${o.scope ? JSON.stringify(o.scope) : "c.scope"}}),5)})}}}` }));
  await page.context().route("https://*.googleapis.com/**", async (r) => {
    const q = r.request(), u = new URL(q.url()), p = u.pathname, json = (b, status = 200, headers = {}) => r.fulfill({ status, json: b, headers: { ...cors, ...headers } }), post = q.method() === "POST";
    if (q.method() === "OPTIONS") return r.fulfill({ status: 204, headers: cors });
    if (p.includes("/drive/")) {
      if (q.headers().authorization !== "Bearer D") return json({ error: { message: "wrong sign-in for Drive" } }, 403);
      log.drive = (log.drive ?? 0) + 1; if (o.off > 0) { o.off--; return json({ error: { code: 403, message: "Google Drive API has not been used in project 123 before or it is disabled.", errors: [{ reason: "accessNotConfigured", domain: "usageLimits" }], status: "PERMISSION_DENIED", details: [{ "@type": "type.googleapis.com/google.rpc.Help" }, { reason: "SERVICE_DISABLED", metadata: { service: "drive.googleapis.com", consumer: "projects/123" } }] } }, 403); }
      if (p.endsWith("/about")) return json({ user: { emailAddress: o.who?.shift() ?? "you@example.com" }, ...(o.quota_ ? { storageQuota: o.quota_ } : {}) });
      if (q.method() === "DELETE") { log.removed.push(p); return r.fulfill({ status: 204, headers: cors }); }
      if (post && p.includes("/upload/")) { log.saved.push(q.postDataJSON()); session = "drive"; return json({}, 200, { Location: "https://www.googleapis.com/upload/drive/v3/files?upload_id=1" }); }
      if (post) { log.made.push(q.postDataJSON()); return json({ id: "FOLDER" }); }
      if (q.method() === "PUT") return chunk();
      const m = p.match(/files\/([\w-]+)$/); if (m) return r.fulfill({ body: disk[m[1]].b, headers: cors });
      return json(/folder/.test(u.searchParams.get("q")) ? { files: o.inDrive ? [{ id: "FOLDER" }] : [] } : { files: Object.values(disk).map(({ b, ...x }) => x) });
    }
    if (q.headers().authorization !== "Bearer Y") return json({ error: { message: "wrong sign-in for YouTube" } }, 403);
    async function chunk() {
      const b = q.postDataBuffer(), [, a, z, all] = q.headers()["content-range"].match(/bytes (?:(\d+)-(\d+)|\*)\/(\d+)/), list = session === "drive" ? log.savedBytes : log.ytBytes;
      if (a === undefined) return r.fulfill({ status: 308, headers: { ...cors, Range: list.at(-1)?.length ? "bytes=0-" + (list.at(-1).length - 1) : "" } });
      if (slip > 0 && +a > 0) { slip--; return r.abort("connectionreset"); }
      if (+a === 0) list.push(b); else { if (list.at(-1).length !== +a) return json({ error: { message: "wrong place" } }, 400); list[list.length - 1] = Buffer.concat([list.at(-1), b]); }
      if (+z + 1 < +all) return r.fulfill({ status: 308, headers: { ...cors, Range: "bytes=0-" + z } });
      if (session === "drive" && !o.badCopy) disk["new" + log.saved.length] = { id: "new" + log.saved.length, size: String(list.at(-1).length), sha256Checksum: sha(list.at(-1)), appProperties: log.saved.at(-1).appProperties, b: list.at(-1) };
      return json(session === "drive" ? { id: "new" + log.saved.length, size: String(list.at(-1).length), sha256Checksum: o.badCopy ? "0" : sha(list.at(-1)) } : { id: "yt" + log.yt.length, status: log.yt.at(-1).status });
    }
    if (p.endsWith("/thumbnails/set")) { log.thumbs.push(u.searchParams.get("videoId")); return json({}); }
    if (p.includes("/upload/youtube")) { if (q.method() === "PUT") return chunk(); if (o.quota) return json({ error: { code: 403, message: "x", errors: [{ reason: "quotaExceeded" }] } }, 403); log.yt.push(q.postDataJSON()); session = "yt"; return json({}, 200, { Location: "https://www.googleapis.com/upload/youtube/v3/videos?upload_id=1" }); }
    if (p.endsWith("/channels")) return json({ items: o.noChannel ? [] : [{ id: "UC1", snippet: { title: "Bizzing Hive", customUrl: "@another-handle" }, contentDetails: { relatedPlaylists: { uploads: "UU1" } } }] });
    if (p.endsWith("/playlists")) { if (post) { log.lists.push(q.postDataJSON()); return json({ id: "PL" + log.lists.length }); } return json({ items: o.lists ?? [] }); }
    if (p.endsWith("/channelSections")) { log.shelves.push(q.postDataJSON()); return json({}); }
    if (p.endsWith("/playlistItems")) { if (post) { log.items.push(q.postDataJSON()); return json({}); } return json({ items: (o.have ?? []).map((h) => ({ contentDetails: { videoId: h.id } })) }); }
    if (p.endsWith("/videos")) return json({ items: o.have ?? [] });
    if (p.endsWith("/reports")) return json({ rows: o.rows ?? [] });
    return json({ error: { message: "not faked: " + p } }, 500);
  });
  await page.context().route("https://www.facebook.com/**", (r) => { const u = new URL(r.request().url()); log.dialog = Object.fromEntries(u.searchParams); return r.fulfill({ status: 302, headers: { Location: `${u.searchParams.get("redirect_uri")}#access_token=U&state=${o.badState ? "nope" : u.searchParams.get("state")}` } }); });
  await page.context().route(/https:\/\/graph(-video)?\.facebook\.com\//, async (r) => {
    const q = r.request(), u = new URL(q.url()), p = u.pathname, json = (b, status = 200) => r.fulfill({ status, json: b, headers: cors }); if (q.method() === "OPTIONS") return r.fulfill({ status: 204, headers: cors });
    if (p.endsWith("/me/accounts")) return json({ data: o.pages ?? [{ id: "P1", name: "Bizzing Hive", access_token: "PT", instagram_business_account: { id: "I1", username: "bizzinghive" } }] });
    if (p.endsWith("/media")) return json({ data: o.gram ?? [] });
    if (q.method() === "GET" && p.endsWith("/videos")) return u.searchParams.get("fields").includes("views") && o.noViews ? json({ error: { code: 100, message: "views" } }, 400) : json({ data: o.fbHave ?? [] });
    const raw = q.postDataBuffer(), t = raw.toString("latin1"), f = (n) => t.match(new RegExp(`name="${n}"\\r\\n\\r\\n([\\s\\S]*?)\\r\\n--`))?.[1], phase = f("upload_phase"); if (f("access_token") !== "PT") return json({ error: { code: 190, message: "bad" } }, 400);
    if (phase === "start") { log.fbSize = +f("file_size"); log.fbBytes.push(0); return json({ upload_session_id: "S", video_id: "V" + (log.fb.length + 1), start_offset: "0", end_offset: String(Math.min(log.fbSize, 4e6)) }); }
    if (phase === "transfer") { const a = +f("start_offset"), len = Math.min(log.fbSize - a, 4e6); log.fbBytes[log.fbBytes.length - 1] += raw.length > len ? len : -1e9; return json({ start_offset: String(a + len), end_offset: String(Math.min(log.fbSize, a + len + 4e6)) }); }
    const utf = Buffer.from(t, "latin1").toString("utf8"), g = (n) => utf.match(new RegExp(`name="${n}"\\r\\n\\r\\n([\\s\\S]*?)\\r\\n--`))?.[1]; log.fb.push({ title: g("title"), description: g("description"), published: g("published"), at: g("scheduled_publish_time") }); return json({ success: true });
  });
  return log;
}
