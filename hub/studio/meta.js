/* Facebook and Instagram. Facebook takes a file and a date from this page. Instagram has no scheduling at all, so a small helper
   (hub/instagram/mirror.mjs) copies each video from the Page once Facebook has published it; the phone's Share button is the other way. */
"use strict";
const V = "v27.0", GRAPH = `https://graph.facebook.com/${V}/`, ASKS = ["pages_show_list", "pages_read_engagement", "pages_manage_posts", "instagram_basic"];
let fb = null, fbVideos = [], gram = [];   // fb = {id, name, token, pic, ig: {id, username}}
const appId = () => keep.get("meta-app");
function metaProblem({ status, text }) {
  let e = {}; try { e = JSON.parse(text).error ?? {}; } catch { /* not JSON */ }
  if (e.code === 190) { fb = null; return new Error("Your Facebook sign-in has ended. Connect again; nothing is lost."); }
  if ([4, 17, 32, 613].includes(e.code)) return new Error("Facebook asked us to slow down. Try again in an hour.");
  if ([10, 200].includes(e.code) || (e.code >= 200 && e.code < 300)) return new Error("Facebook didn’t give this tool permission. Connect again and leave every switch on.");
  return new Error(status ? `Facebook said: ${e.error_user_msg ?? e.message ?? "error " + status}` : "The connection dropped. Check your internet and try again.");
}
async function meta(method, path, q = {}, t = fb?.token) { try { const p = new URLSearchParams({ ...q, access_token: t }); return JSON.parse((await http(method, GRAPH + path + (method === "GET" ? "?" + p : ""), method === "GET" ? {} : { body: p })).responseText); } catch (e) { throw metaProblem(e); } }

/** Facebook's own sign-in window. Its answer comes back to signed-in.html on this site, never through anyone else. */
function metaSignIn() {
  const id = appId(); if (!/^\d{10,20}$/.test(id)) return Promise.reject(new Error("Paste your Meta App ID first. It’s a long number."));
  const state = crypto.randomUUID(), back = new URL("signed-in.html", location.href).href, w = window.open(`https://www.facebook.com/${V}/dialog/oauth?` + new URLSearchParams({ client_id: id, redirect_uri: back, response_type: "token", scope: ASKS.join(","), state }), "meta", "width=640,height=760");
  if (!w) return Promise.reject(new Error("Your browser blocked Facebook’s window. Allow pop-ups for this page, then try again."));
  return new Promise((ok, no) => {
    const line = new BroadcastChannel("bizzing-hub-meta"), stop = setTimeout(() => { line.close(); no(new Error("Facebook’s window didn’t finish. Try again.")); }, 5 * 60e3);
    line.onmessage = ({ data }) => { if (data.state !== state) return; clearTimeout(stop); line.close(); if (data.access_token) ok(data.access_token); else no(new Error(data.error_description ? "Facebook said: " + data.error_description : "Facebook didn’t sign you in. Try again.")); };
  });
}
async function loadPages(t) {
  const all = (await meta("GET", "me/accounts", { fields: "id,name,access_token,picture{url},instagram_business_account{id,username}", limit: "100" }, t)).data ?? [];
  if (!all.length) throw new Error("Facebook shows no Page for this account. Make the Bizzing Hub Page first, or connect again and tick it.");
  return all.map((p) => ({ id: p.id, name: p.name, token: p.access_token, pic: p.picture?.data?.url ?? "", ig: p.instagram_business_account ?? null }));
}
async function loadMeta() {
  if (!fb) return; const f = "id,title,description,published,scheduled_publish_time,created_time,permalink_url", ask = (fields) => meta("GET", fb.id + "/videos", { type: "uploaded", fields, limit: "100" });
  fbVideos = (await ask(f + ",views").catch((e) => { if (!fb) throw e; return ask(f); })).data ?? [];   // an older Page may not offer view counts
  gram = fb.ig ? ((await meta("GET", fb.ig.id + "/media", { fields: "id,caption,permalink,timestamp,like_count,comments_count", limit: "50" })).data ?? []) : [];
}
const words = (v, s, place) => [v.title, "", v.caption || v.desc.split("\n\n")[0], "", place === "ig" ? `${s.call}: link in our bio.` : `${s.call}: ${v.link || s.link}`, "", ...(v.ai ? ["Voice and pictures made with AI."] : []), (v.tags ?? []).slice(0, 4).map((t) => "#" + t.replace(/[^\p{L}\p{N}]/gu, "")).join(" ")].join("\n").replace(/\n{3,}/g, "\n\n").trim();
async function toFacebook(v, s, blob, at, onPct) {
  const url = `https://graph-video.facebook.com/${V}/${fb.id}/videos`, post = async (o, n) => { const f = new FormData(); f.append("access_token", fb.token); for (const k in o) f.append(k, o[k]); try { return JSON.parse((await http("POST", url, { body: f, onPct: n })).responseText); } catch (e) { throw metaProblem(e); } };
  let r = await post({ upload_phase: "start", file_size: String(blob.size) }); const { upload_session_id, video_id } = r;
  while (+r.start_offset < +r.end_offset) {
    const a = +r.start_offset, b = +r.end_offset; let err;
    for (let i = 0; i < 4; i++) { try { r = await post({ upload_phase: "transfer", upload_session_id, start_offset: String(a), video_file_chunk: blob.slice(a, b) }, (n) => onPct(Math.min(100, (a + n) / blob.size * 100))); err = null; break; } catch (e) { err = e; if (!fb) break; await nap(1500 * 2 ** i); } } if (err) throw err;
  }
  const done = await post({ upload_phase: "finish", upload_session_id, title: v.title, description: words(v, s, "fb"), ...(at ? { published: "false", scheduled_publish_time: String(Math.floor(at / 1000)) } : { published: "true" }) });
  if (!done.success) throw new Error("Facebook didn’t accept the video. Try again."); fbVideos.unshift({ id: video_id, title: v.title, description: v.title, published: !at, scheduled_publish_time: at ? at.toISOString() : undefined, created_time: new Date().toISOString() }); return { id: video_id, notes: [] };
}
