/* YouTube and Google Drive. They are two separate sign-ins on purpose: a channel can have its own identity, and that identity has no Drive. */
"use strict";
const G = "https://www.googleapis.com/", SCOPE = { yt: [G + "auth/youtube", G + "auth/yt-analytics.readonly"], drive: [G + "auth/drive.file"] };
const FOLDER = "Bizzing Hive", MARK = "bizz-";
const token = { yt: "", drive: "" }; let channel = null, lists = {}, tube = [], folder = null, saved = {};

const PLAIN = {
  quotaExceeded: "YouTube’s daily limit for this tool is reached. Come back tomorrow and tap Send again.", rateLimitExceeded: "Google asked us to slow down. Wait a minute and try again.", RATE_LIMIT_EXCEEDED: "Google asked us to slow down. Wait a minute and try again.",
  uploadLimitExceeded: "Your channel has reached YouTube’s upload limit for today. Come back tomorrow and tap Send again.", youtubeSignupRequired: "This Google account has no YouTube channel. Make the Bizzing Hive channel first, then connect again.",
  insufficientPermissions: "Google didn’t give this tool permission. Connect again and tick every box Google shows you.", ACCESS_TOKEN_SCOPE_INSUFFICIENT: "Google didn’t give this tool permission. Connect again and tick every box Google shows you.",
  invalidPublishAt: "That date and time has passed. Pick a later one.", authError: "Your Google sign-in has ended. Connect again; nothing is lost.", storageQuotaExceeded: "Your Google Drive is full. Empty its bin, delete big files, or get more space at one.google.com/storage. Then press Save again.",
};
/** Each service has its own switch in Google Cloud. Until it's on, Google turns every request away. */
const SERVICE = { yt: ["YouTube Data API", "youtube.googleapis.com"], drive: ["Google Drive API", "drive.googleapis.com"] };
function googleProblem(who, { status, text }) {
  let e = {}; try { e = JSON.parse(text).error ?? {}; } catch { /* not JSON */ }
  const reason = e.errors?.[0]?.reason, detail = e.details?.find((d) => d.reason)?.reason, off = reason === "accessNotConfigured" || detail === "SERVICE_DISABLED", err = new Error(off ? `The ${SERVICE[who === "yt" ? "yt" : "drive"][0]} isn’t switched on yet.` : PLAIN[detail] ?? PLAIN[reason] ?? (status === 401 ? PLAIN.authError : status ? `Google said: ${e.message ?? "error " + status}` : "The connection dropped. Check your internet and try again."));
  if (status === 401) token[who] = ""; err.reason = reason ?? detail ?? ""; err.status = status; err.off = off; return err;
}
async function gcall(who, method, url, o = {}) { try { return await http(method, url, { ...o, headers: { Authorization: "Bearer " + token[who], ...o.headers } }); } catch (e) { throw googleProblem(who, e); } }
const ytGet = async (path, q) => JSON.parse((await gcall("yt", "GET", "https://youtube.googleapis.com/youtube/v3/" + path + "?" + new URLSearchParams(q))).responseText);
const ytPost = async (path, part, body) => JSON.parse((await gcall("yt", "POST", `https://youtube.googleapis.com/youtube/v3/${path}?part=${part}`, { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })).responseText);
async function pages(path, q, most = 10) { const out = []; let t = ""; for (let i = 0; i < most; i++) { const r = await ytGet(path, { ...q, maxResults: "50", ...(t ? { pageToken: t } : {}) }); out.push(...(r.items ?? [])); t = r.nextPageToken; if (!t) break; } return out; }

/* ---------- sign in ---------- */
const gsi = () => window.google?.accounts?.oauth2 ? Promise.resolve() : new Promise((ok, no) => document.head.append(el("script", { src: "https://accounts.google.com/gsi/client", onload: ok, onerror: () => no(new Error("Google’s sign-in didn’t load. Check your internet or your ad blocker.")) })));
/** The Client ID made for Uprooters Studio works here too: both pages are on the same site. */
const clientId = () => { let old = ""; try { old = localStorage.getItem("studio-client") ?? ""; } catch { /* none */ } return keep.get("client") || old; };
const goodId = (id) => /^[\w-]+\.apps\.googleusercontent\.com$/.test(id);
/** Google shows a refusal only in its own window, and tells this page no more than “closed”. So the page lists what that window can say, and what fixes each. */
const refused = (t) => Object.assign(new Error(t), { refused: true });
/** A Client ID starts with the number of its Google project, so every link can open the right project by itself. */
const project = () => (goodId(clientId()) && /^(\d+)-/.exec(clientId())?.[1]) || "";
const cloud = (path) => "https://console.cloud.google.com/" + path + (project() && path !== "projectcreate" ? "?project=" + project() : "");
const AUDIENCE = ["auth/audience", "Open Audience"], CLIENTS = ["auth/clients", "Open Google clients"];
const REFUSALS = [
  ["Google hasn’t verified this app", "This one is normal: it’s your own app. Press Continue. If you only see “Back to safety”, press Advanced first, then the link to go on.", null],
  ["Error 403: access_denied", "Your Gmail isn’t on the guest list yet. Open Audience, find Test users, press Add users, type the Gmail address you’re signing in with, and save.", AUDIENCE],
  ["Error 403: org_internal", "The Google project belongs to a work account and lets in only that company. Open Audience and press Make external. Then add your Gmail under Test users on the same page.", AUDIENCE],
  ["Error 400: admin_policy_enforced", "That’s a work account, and the company blocks tools like this one. Try again and pick your own Gmail.", null],
  ["Error 400: origin_mismatch", "Google doesn’t know this page’s address. Open the client, and under Authorized JavaScript origins add the address below. Save, then wait five minutes.", CLIENTS, true],
  ["Error 401: invalid_client", "The Client ID on this page is wrong, or was deleted. Copy it again from Google and paste it in Set up.", CLIENTS],
  ["Error 403: disallowed_useragent", "Google doesn’t allow sign-in inside another app. Open this page in Safari or Chrome itself.", null],
];
/** Pages opened inside another app (a chat, Instagram, Gmail) can’t use Google’s sign-in. */
const insideAnApp = (ua = navigator.userAgent) => /; wv\)|FBAN|FBAV|Instagram|\bLine\/|GSA\//.test(ua) || (/iPhone|iPad/.test(ua) && !/Safari\//.test(ua));
async function signIn(who, change) {
  const id = clientId(); if (!goodId(id)) throw new Error("Paste your Google Client ID first. It ends in .apps.googleusercontent.com.");
  if (insideAnApp()) throw new Error("Google doesn’t allow sign-in inside another app. Open this page in Safari or Chrome, then connect.");
  await gsi();
  return new Promise((ok, no) => window.google.accounts.oauth2.initTokenClient({
    client_id: id, scope: SCOPE[who].join(" "), include_granted_scopes: false,
    error_callback: (e) => no(e.type === "popup_failed_to_open" ? new Error("Your browser blocked Google’s window. Allow pop-ups for this page, then try again.") : refused("Google’s window closed before you were let in.")),
    callback: (r) => { if (r.error) return no(refused(r.error === "access_denied" ? "Google said no, or Cancel was pressed." : "Google said: " + r.error)); if (!(r.scope ?? "").split(" ").includes(SCOPE[who][0])) return no(new Error(PLAIN.insufficientPermissions)); token[who] = r.access_token; ok(); },
  }).requestAccessToken({ prompt: change ? "select_account" : "", ...(who === "drive" && !change && keep.get("drive-home") ? { login_hint: keep.get("drive-home") } : {}) }));
}

/* ---------- YouTube ---------- */
async function loadChannel() {
  const c = (await ytGet("channels", { part: "snippet,contentDetails", mine: "true" })).items?.[0]; if (!c) { token.yt = ""; throw new Error(PLAIN.youtubeSignupRequired); }
  channel = { id: c.id, name: c.snippet.title, handle: c.snippet.customUrl ?? "", pic: c.snippet.thumbnails?.default?.url ?? "", uploads: c.contentDetails.relatedPlaylists.uploads };
  lists = Object.fromEntries((await pages("playlists", { part: "snippet", mine: "true" }, 4)).map((p) => [same(p.snippet.title), p.id])); await loadTube();
}
/** What is on the channel already, whoever put it there: so nothing goes up twice, from any device. */
async function loadTube() {
  let ids = []; try { ids = (await pages("playlistItems", { part: "contentDetails", playlistId: channel.uploads })).map((i) => i.contentDetails.videoId); } catch (e) { if (e.reason !== "playlistNotFound") throw e; }
  const known = Object.values(keep.json("sent")).map((s) => s.yt).filter((x) => x && x !== BY_HAND && !ids.includes(x)), all = [...ids, ...known]; tube = [];
  for (let i = 0; i < all.length; i += 50) tube.push(...((await ytGet("videos", { part: "snippet,status,statistics", id: all.slice(i, i + 50).join(","), maxResults: "50" })).items ?? []));
}
/** Each subject is a playlist, and each playlist is a shelf on the channel's front page. */
async function subjectList(s) {
  const k = same(s.list); if (lists[k]) return lists[k];
  const p = await ytPost("playlists", "snippet,status", { snippet: { title: s.list, description: `${s.about} ${s.link}` }, status: { privacyStatus: "public" } }); lists[k] = p.id;
  try { await ytPost("channelSections", "snippet,contentDetails", { snippet: { type: "singlePlaylist" }, contentDetails: { playlists: [p.id] } }); } catch { /* the shelf is a nicety; the list is what matters */ }
  return p.id;
}
const tidy = (t) => t.replace(/[<>]/g, "");   // YouTube refuses these two
const CHUNK = 8 * 1024 * 1024;               // a multiple of 256 KB, as YouTube asks
/** Sends a file in pieces and picks up where it stopped if the connection drops. */
async function inPieces(who, to, blob, type, onPct) {
  let at = 0, slips = 0; const me = () => ({ Authorization: "Bearer " + token[who] });
  while (true) {
    const end = Math.min(at + CHUNK, blob.size);
    try {
      const x = await http("PUT", to, { headers: { ...me(), "Content-Type": type, "Content-Range": `bytes ${at}-${end - 1}/${blob.size}` }, body: blob.slice(at, end), onPct: (n) => onPct((at + n) / blob.size * 100) });
      if (x.status !== 308) return JSON.parse(x.responseText);
      at = +(x.getResponseHeader("Range")?.split("-")[1] ?? end - 1) + 1; slips = 0;
    } catch (e) {
      if ((e.status && e.status < 500) || ++slips > 5) throw googleProblem(who, e); await nap(1000 * 2 ** slips);
      try { const q = await http("PUT", to, { headers: { ...me(), "Content-Range": `bytes */${blob.size}` } }); if (q.status !== 308) return JSON.parse(q.responseText); const r = q.getResponseHeader("Range"); at = r ? +r.split("-")[1] + 1 : 0; } catch { /* still down: try the same piece again */ }
    }
  }
}
async function toYouTube(v, s, blob, at, onPct) {
  const meta = JSON.stringify({ snippet: { title: tidy(v.title), description: tidy(v.desc), tags: [...v.tags, MARK + v.id], categoryId: "27", defaultLanguage: "en", defaultAudioLanguage: "en" }, status: { ...(at ? { privacyStatus: "private", publishAt: at.toISOString() } : { privacyStatus: "public" }), selfDeclaredMadeForKids: v.kids } });
  const type = "video/mp4", x = await gcall("yt", "POST", G + "upload/youtube/v3/videos?part=snippet,status&uploadType=resumable", { headers: { "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": type, "X-Upload-Content-Length": String(blob.size) }, body: meta }), to = x.getResponseHeader("Location");
  if (!to || !new URL(to).hostname.endsWith(".googleapis.com")) throw new Error("YouTube didn’t say where to send the file. Try again.");
  const r = await inPieces("yt", to, blob, type, onPct), notes = [];
  tube.unshift({ id: r.id, snippet: { title: v.title, tags: [MARK + v.id] }, status: { privacyStatus: r.status?.privacyStatus ?? (at ? "private" : "public"), publishAt: r.status?.publishAt ?? at?.toISOString() } });
  try { await ytPost("playlistItems", "snippet", { snippet: { playlistId: await subjectList(s), resourceId: { kind: "youtube#video", videoId: r.id } } }); } catch (e) { notes.push(`it isn’t in the ${s.name} playlist yet (${e.message})`); }
  if (v.kind === "film" && v.coverBlob) try { await gcall("yt", "POST", G + "upload/youtube/v3/thumbnails/set?videoId=" + encodeURIComponent(r.id), { headers: { "Content-Type": "image/jpeg" }, body: v.coverBlob }); } catch { notes.push("YouTube didn’t take the cover picture. Verify your phone number at youtube.com/verify, then add the cover in YouTube Studio"); }
  return { id: r.id, notes };
}

/* ---------- Storage. A new video waits in git, in the branch below, until this page has saved it to Drive as one file.
   Claude then deletes it from git. Titles, words and covers stay in git; Drive holds only finished videos. ---------- */
const GIT = "https://raw.githubusercontent.com/aayuvis/Bizzing-Videos/hub-videos/", MP4 = "video/mp4";
const drive = async (path, q) => JSON.parse((await gcall("drive", "GET", G + "drive/v3/" + path + "?" + new URLSearchParams(q))).responseText);
/** GitHub’s second address for the same files. It allows only about 60 requests an hour, so it’s the backup. */
const GIT2 = (name) => "https://api.github.com/repos/aayuvis/Bizzing-Videos/contents/" + name.split("?")[0] + "?ref=hub-videos";
/** Gets one file, and stops waiting if nothing arrives for 30 seconds. */
async function getOnce(url, headers, onBytes) {
  const stop = new AbortController(); let t; const wait = () => { clearTimeout(t); t = setTimeout(() => stop.abort(), 30000); };
  try {
    wait(); const r = await fetch(url, { headers, signal: stop.signal }); if (!r.ok) throw Object.assign(new Error("GitHub answered " + r.status), { status: r.status });
    const got = [], from = r.body.getReader(); let n = 0; while (true) { const { done, value } = await from.read(); if (done) break; got.push(value); n += value.length; onBytes(n); wait(); } return new Blob(got);
  } finally { clearTimeout(t); }
}
/** A busy GitHub is not a missing file. It tries again, then the second address, and says “gone” only if both say so. */
async function gitFile(name, onBytes = () => {}) {
  const said = []; for (const second of [false, false, true, false, true]) {
    if (said.length) await nap(1000 * 2 ** (said.length - 1));
    try { return await getOnce(second ? GIT2(name) : GIT + name, second ? { Accept: "application/vnd.github.raw+json" } : {}, onBytes); } catch (e) { said.push({ second, status: e.status ?? 0 }); }
    if ([false, true].every((s) => said.some((x) => x.second === s && x.status === 404))) throw Object.assign(new Error("That file isn’t in git any more. Reload the page."), { status: 404 });
  }
  const last = said.map((x) => x.status).filter(Boolean).at(-1); throw new Error(last ? `GitHub is busy just now (it answered ${last}). Nothing is lost. Wait a few minutes, then try again.` : "The connection dropped. Check your internet, keep this page open, and try again.");
}
async function driveFile(id) { let r; try { r = await fetch(G + "drive/v3/files/" + encodeURIComponent(id) + "?alt=media", { headers: { Authorization: "Bearer " + token.drive } }); } catch { throw googleProblem("drive", { status: 0, text: "" }); } if (!r.ok) throw googleProblem("drive", { status: r.status, text: await r.text() }); return r.blob(); }
async function loadList() { try { return JSON.parse(await (await gitFile("list.json?" + Date.now())).text()); } catch (e) { if (e.status === 404) return []; throw e; } }
let room = Infinity;   // free space in the connected Drive, in bytes; a Drive with no limit doesn't say
/** Whose Drive this is, so a video can never land in the wrong account, and how much fits in it. It asks with a sign-in that can't save anything yet. */
async function aboutDrive(t) {
  token.probe = t; try { const a = JSON.parse((await gcall("probe", "GET", G + "drive/v3/about?" + new URLSearchParams({ fields: "user(emailAddress),storageQuota(limit,usage)" }))).responseText), q = a.storageQuota; return { who: a.user.emailAddress, room: q?.limit ? Math.max(0, q.limit - q.usage) : Infinity }; } finally { token.probe = ""; }
}
/** This page can see only the files it saved itself, never the rest of the Drive. */
async function loadDrive() {
  saved = {}; folder = (await drive("files", { q: `name = '${FOLDER}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false`, fields: "files(id)", orderBy: "createdTime" })).files?.[0]?.id ?? null;
  let t = ""; do { const r = await drive("files", { q: `mimeType = '${MP4}' and trashed = false`, fields: "nextPageToken,files(id,size,sha256Checksum,appProperties)", pageSize: "1000", ...(t ? { pageToken: t } : {}) }); for (const x of r.files ?? []) if (x.appProperties?.hub) saved[x.appProperties.hub] = x; t = r.nextPageToken; } while (t);
}
const right = (x, v) => (!v.size || +x.size === v.size) && (!v.sha256 || !x.sha256Checksum || x.sha256Checksum === v.sha256);
const inDrive = (v) => (token.drive && saved[v.id] && right(saved[v.id], v) ? saved[v.id] : null), can = (v) => !!(v.blob || inDrive(v) || v.parts?.length);
/** The whole video, kept for this visit, so saving it, watching it and sending it is one download. */
async function film(v, onPct = () => {}) {
  if (v.blob) return v.blob; if (!can(v)) throw new Error("This video isn’t in this Drive, and it’s no longer in git.");
  const d = inDrive(v), from = d ? [() => driveFile(d.id)] : v.parts.map((n, i) => () => gitFile(n, (b) => { at[i] = b; if (v.size && !over) onPct(Math.min(100, at.reduce((x, y) => x + y, 0) / v.size * 100)); })), at = from.map(() => 0), got = []; let next = 0, over = false;
  try { await Promise.all(Array.from({ length: Math.min(2, from.length) }, async () => { while (next < from.length && !over) { const i = next++; got[i] = await from[i](); } })); } finally { over = true; }   // nothing moves the bar after it has stopped
  const b = new Blob(got, { type: MP4 }); if (v.size && b.size !== v.size) throw new Error("The video didn’t arrive whole. Try again."); return (v.blob = b);
}
/** Saves the finished video to Drive as one normal file, then checks Google has every byte. */
async function saveToDrive(v, onPct) {
  if (inDrive(v)) return; if (v.size > room) throw new Error(PLAIN.storageQuotaExceeded); const b = await film(v, (p) => onPct(p / 2)), post = (path, body, more = {}) => gcall("drive", "POST", G + path, { headers: { "Content-Type": "application/json; charset=UTF-8", ...more }, body: JSON.stringify(body) });
  folder ??= JSON.parse((await post("drive/v3/files?fields=id", { name: FOLDER, mimeType: "application/vnd.google-apps.folder" })).responseText).id;
  const name = v.title.replace(/[\\/:*?"<>|]+/g, " ").replace(/\s+/g, " ").trim() + ".mp4";
  const to = (await post("upload/drive/v3/files?uploadType=resumable&fields=id,size,sha256Checksum", { name, parents: [folder], appProperties: { hub: v.id } }, { "X-Upload-Content-Type": MP4, "X-Upload-Content-Length": String(b.size) })).getResponseHeader("Location");
  if (!to || !new URL(to).hostname.endsWith(".googleapis.com")) throw new Error("Google Drive didn’t say where to send the file. Try again.");
  const r = await inPieces("drive", to, b, MP4, (p) => onPct(50 + p / 2)); if (!right(r, v.size ? v : { size: b.size })) { await gcall("drive", "DELETE", G + "drive/v3/files/" + r.id).catch(() => {}); throw new Error("Drive didn’t get the whole video, so the bad copy was removed. Tap Save again."); }
  saved[v.id] = r; room -= b.size;
}
