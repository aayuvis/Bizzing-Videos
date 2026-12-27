/* YouTube and Google Drive. They are two separate sign-ins on purpose: a channel can have its own identity, and that identity has no Drive. */
"use strict";
const G = "https://www.googleapis.com/", SCOPE = { yt: [G + "auth/youtube", G + "auth/yt-analytics.readonly"], drive: [G + "auth/drive.readonly", G + "auth/drive.file"] };
const FOLDER = "Bizzing Hub videos", MARK = "bizz-";
const token = { yt: "", drive: "" }; let channel = null, lists = {}, tube = [], folder = null;

const PLAIN = {
  quotaExceeded: "YouTube’s daily limit for this tool is reached. Come back tomorrow and tap Send again.", rateLimitExceeded: "Google asked us to slow down. Wait a minute and try again.", RATE_LIMIT_EXCEEDED: "Google asked us to slow down. Wait a minute and try again.",
  uploadLimitExceeded: "Your channel has reached YouTube’s upload limit for today. Come back tomorrow and tap Send again.", youtubeSignupRequired: "This Google account has no YouTube channel. Make the Bizzing Hub channel first, then connect again.",
  accessNotConfigured: "One Google service isn’t switched on yet. Open Set up, do “Switch on the free services”, then wait five minutes.", SERVICE_DISABLED: "One Google service isn’t switched on yet. Open Set up, do “Switch on the free services”, then wait five minutes.",
  insufficientPermissions: "Google didn’t give this tool permission. Connect again and tick every box Google shows you.", ACCESS_TOKEN_SCOPE_INSUFFICIENT: "Google didn’t give this tool permission. Connect again and tick every box Google shows you.",
  invalidPublishAt: "That date and time has passed. Pick a later one.", authError: "Your Google sign-in has ended. Connect again; nothing is lost.", storageQuotaExceeded: "Your Google Drive is full.",
};
function googleProblem(who, { status, text }) {
  let e = {}; try { e = JSON.parse(text).error ?? {}; } catch { /* not JSON */ }
  const reason = e.errors?.[0]?.reason, detail = e.details?.find((d) => d.reason)?.reason, err = new Error(PLAIN[detail] ?? PLAIN[reason] ?? (status === 401 ? PLAIN.authError : status ? `Google said: ${e.message ?? "error " + status}` : "The connection dropped. Check your internet and try again."));
  if (status === 401) token[who] = ""; err.reason = reason ?? detail ?? ""; err.status = status; return err;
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
async function signIn(who, change) {
  const id = clientId(); if (!goodId(id)) throw new Error("Paste your Google Client ID first. It ends in .apps.googleusercontent.com.");
  await gsi();
  return new Promise((ok, no) => window.google.accounts.oauth2.initTokenClient({
    client_id: id, scope: SCOPE[who].join(" "), include_granted_scopes: false,
    error_callback: (e) => no(new Error(e.type === "popup_failed_to_open" ? "Your browser blocked Google’s window. Allow pop-ups for this page, then try again." : "Google’s window was closed before you finished. Try again.")),
    callback: (r) => { if (r.error) return no(new Error(r.error === "access_denied" ? "Google said no. Check that your email is on the Test users list." : "Google said: " + r.error)); if (!SCOPE[who].every((s) => (r.scope ?? "").split(" ").includes(s))) return no(new Error(PLAIN.insufficientPermissions)); token[who] = r.access_token; ok(); },
  }).requestAccessToken({ prompt: change ? "select_account" : "" }));
}

/* ---------- YouTube ---------- */
async function loadChannel() {
  const c = (await ytGet("channels", { part: "snippet,contentDetails", mine: "true" })).items?.[0]; if (!c) { token.yt = ""; throw new Error(PLAIN.youtubeSignupRequired); }
  channel = { id: c.id, name: c.snippet.title, pic: c.snippet.thumbnails?.default?.url ?? "", uploads: c.contentDetails.relatedPlaylists.uploads };
  lists = Object.fromEntries((await pages("playlists", { part: "snippet", mine: "true" }, 4)).map((p) => [same(p.snippet.title), p.id])); await loadTube();
}
/** What is on the channel already, whoever put it there: so nothing goes up twice, from any device. */
async function loadTube() {
  let ids = []; try { ids = (await pages("playlistItems", { part: "contentDetails", playlistId: channel.uploads })).map((i) => i.contentDetails.videoId); } catch (e) { if (e.reason !== "playlistNotFound") throw e; }
  const known = Object.values(keep.json("sent")).map((s) => s.yt).filter((x) => x && !ids.includes(x)), all = [...ids, ...known]; tube = [];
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
  const meta = JSON.stringify({ snippet: { title: tidy(v.title), description: tidy(v.desc), tags: [...v.tags, MARK + v.id], categoryId: "27", defaultLanguage: "en", defaultAudioLanguage: "en" }, status: { ...(at ? { privacyStatus: "private", publishAt: at.toISOString() } : { privacyStatus: "public" }), selfDeclaredMadeForKids: v.kids, containsSyntheticMedia: v.ai } });
  const type = "video/mp4", x = await gcall("yt", "POST", G + "upload/youtube/v3/videos?part=snippet,status&uploadType=resumable", { headers: { "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": type, "X-Upload-Content-Length": String(blob.size) }, body: meta }), to = x.getResponseHeader("Location");
  if (!to || !new URL(to).hostname.endsWith(".googleapis.com")) throw new Error("YouTube didn’t say where to send the file. Try again.");
  const r = await inPieces("yt", to, blob, type, onPct), notes = [];
  tube.unshift({ id: r.id, snippet: { title: v.title, tags: [MARK + v.id] }, status: { privacyStatus: r.status?.privacyStatus ?? (at ? "private" : "public"), publishAt: r.status?.publishAt ?? at?.toISOString() } });
  try { await ytPost("playlistItems", "snippet", { snippet: { playlistId: await subjectList(s), resourceId: { kind: "youtube#video", videoId: r.id } } }); } catch (e) { notes.push(`it isn’t in the ${s.name} playlist yet (${e.message})`); }
  if (v.kind === "film" && v.coverBlob) try { await gcall("yt", "POST", G + "upload/youtube/v3/thumbnails/set?videoId=" + encodeURIComponent(r.id), { headers: { "Content-Type": "image/jpeg" }, body: v.coverBlob }); } catch { notes.push("YouTube didn’t take the cover picture. Verify your phone number at youtube.com/verify, then add the cover in YouTube Studio"); }
  return { id: r.id, notes };
}

/* ---------- Drive: the folder is the inbox. Claude puts NAME.json, NAME.jpg and NAME.mp4 (or .mp4.001, .002 for big ones) in it. ---------- */
const drive = async (path, q) => JSON.parse((await gcall("drive", "GET", G + "drive/v3/" + path + "?" + new URLSearchParams(q))).responseText);
async function driveFile(id) { let r; try { r = await fetch(G + "drive/v3/files/" + encodeURIComponent(id) + "?alt=media", { headers: { Authorization: "Bearer " + token.drive } }); } catch { throw googleProblem("drive", { status: 0, text: "" }); } if (!r.ok) throw googleProblem("drive", { status: r.status, text: await r.text() }); return r.blob(); }
async function loadDrive() {
  const f = (await drive("files", { q: `name = '${FOLDER}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false`, fields: "files(id)", orderBy: "createdTime" })).files ?? []; if (!f.length) { folder = null; return []; }
  folder = f[0].id; const all = []; let t = ""; do { const r = await drive("files", { q: `'${folder}' in parents and trashed = false`, fields: "nextPageToken,files(id,name,size,createdTime)", pageSize: "1000", ...(t ? { pageToken: t } : {}) }); all.push(...r.files); t = r.nextPageToken; } while (t);
  const cards = all.filter((x) => /^[a-z0-9-]+\.json$/.test(x.name)).sort((a, b) => b.createdTime.localeCompare(a.createdTime)).filter((x, i, l) => l.findIndex((y) => y.name === x.name) === i);
  return (await Promise.all(cards.map(async (c) => {
    const id = c.name.slice(0, -5); let j; try { j = JSON.parse(await (await driveFile(c.id)).text()); } catch { return null; }
    const newest = (n) => all.filter((x) => x.name === n).sort((a, b) => b.createdTime.localeCompare(a.createdTime))[0], names = j.parts > 1 ? Array.from({ length: j.parts }, (_, i) => `${id}.mp4.${String(i + 1).padStart(3, "0")}`) : [id + ".mp4"], files = names.map(newest), whole = newest(id + ".mp4");
    const src = whole && +whole.size === j.size ? [whole] : files; return { ...j, id, made: c.createdTime, files: src.filter(Boolean), ready: src.every(Boolean) && src.reduce((n, x) => n + +x.size, 0) === j.size, whole: src.length === 1, cover: newest(id + ".jpg")?.id };
  }))).filter(Boolean);
}
/** The whole film, put back together. Kept for this visit, so watching it and sending it is one download. */
async function film(v, onPct = () => {}) {
  if (v.blob) return v.blob; if (!v.ready) throw new Error("This video is still being saved to Drive. Tap Refresh in a minute.");
  const got = new Array(v.files.length); let next = 0, done = 0;
  await Promise.all(Array.from({ length: Math.min(4, v.files.length) }, async () => { while (next < v.files.length) { const i = next++; got[i] = await driveFile(v.files[i].id); onPct(++done / v.files.length * 100); } }));
  const b = new Blob(got, { type: "video/mp4" }); if (v.size && b.size !== v.size) throw new Error("The video didn’t arrive whole from Drive. Try again."); return (v.blob = b);
}
/** Big films reach Drive in pieces. This saves them back as one normal video. */
async function saveWhole(v, onPct) {
  const b = await film(v, (p) => onPct(p / 2)), go = async (parents) => (await gcall("drive", "POST", G + "upload/drive/v3/files?uploadType=resumable", { headers: { "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": String(b.size) }, body: JSON.stringify({ name: v.id + ".mp4", ...(parents ? { parents } : {}) }) })).getResponseHeader("Location");
  let to, home = false; try { to = await go([folder]); } catch (e) { if (![403, 404].includes(e.status)) throw e; to = await go(null); home = true; }
  await inPieces("drive", to, b, "video/mp4", (p) => onPct(50 + p / 2)); if (!home) v.whole = true; return home;
}
