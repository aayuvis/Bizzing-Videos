#!/usr/bin/env node
/* The Instagram helper. Instagram's API can't schedule, so this runs every hour: it finds videos that have just gone out on the
   Facebook Page and posts each one to the linked Instagram account, once.
   It needs one secret, META_TOKEN, and prints no names, links or keys, because this project's logs are public. */
const V = "v27.0", G = `https://graph.facebook.com/${V}/`, HOURS = 26, MOST = 2;

export const plain = (t) => (t ?? "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
export const first = (t) => plain((t ?? "").split("\n")[0]);
/** Links aren't tappable in an Instagram caption, so the link line becomes "link in our bio". */
export const caption = (t) => (t ?? "").split("\n").map((l) => (/https?:\/\//.test(l) ? l.replace(/https?:\/\/\S+/g, "link in our bio") : l)).join("\n").trim().slice(0, 2200);
/** Out on Facebook in the last day, short enough to be a reel, tall, and not on Instagram yet. Oldest first. */
export const due = (videos, posts, now) => videos.filter((v) => v.published !== false && now - Date.parse(v.created_time) < HOURS * 36e5 && Date.parse(v.created_time) <= now && v.length >= 3 && v.length <= 900 && tall(v) && first(v.description) && !posts.some((p) => first(p.caption) === first(v.description))).sort((a, b) => Date.parse(a.created_time) - Date.parse(b.created_time)).slice(0, MOST);
const tall = (v) => { const f = (v.format ?? []).find((x) => x.height && x.width); return !f || f.height > f.width; };

export async function run({ token, fetch: f = fetch, now = Date.now(), wait = (ms) => new Promise((r) => setTimeout(r, ms)), log = console.log }) {
  const call = async (method, path, q = {}, t = token) => {
    const r = await f(G + path + "?" + new URLSearchParams(q), { method, headers: { Authorization: "Bearer " + t } }), j = await r.json().catch(() => ({}));
    if (!r.ok || j.error) throw new Error(`Meta refused a step (code ${j.error?.code ?? r.status}${j.error?.error_subcode ? "/" + j.error.error_subcode : ""}). ${j.error?.code === 190 ? "The key has ended: make a new one and update META_TOKEN." : [10, 200].includes(j.error?.code) ? "The key is missing a permission: see hub/instagram/README.md, step 1." : ""}`.trim()); return j;
  };
  const page = ((await call("GET", "me/accounts", { fields: "id,access_token,instagram_business_account" })).data ?? []).find((p) => p.instagram_business_account); if (!page) throw new Error("No Page with a linked Instagram account. Link them, then give the helper both.");
  const t = page.access_token, ig = page.instagram_business_account.id;
  const videos = (await call("GET", page.id + "/videos", { type: "uploaded", fields: "id,description,published,created_time,length,source,format", limit: "25" }, t)).data ?? [], posts = (await call("GET", ig + "/media", { fields: "caption", limit: "50" }, t)).data ?? [], list = due(videos, posts, now);
  if (!list.length) { log("Nothing new to copy."); return 0; }
  for (const v of list) {
    const got = await f(v.source); if (!got.ok) throw new Error("Facebook didn’t hand over the video. It will try again in an hour."); const body = Buffer.from(await got.arrayBuffer());
    const box = await call("POST", ig + "/media", { media_type: "REELS", upload_type: "resumable", caption: caption(v.description), share_to_feed: "true", ...(/made with AI/i.test(v.description) ? { is_ai_generated: "true" } : {}) }, t);
    const up = await f(`https://rupload.facebook.com/ig-api-upload/${V}/${box.id}`, { method: "POST", headers: { Authorization: "OAuth " + t, offset: "0", file_size: String(body.length) }, body }); if (!up.ok) throw new Error(`Instagram didn’t take the file (${up.status}). It will try again in an hour.`);
    let state = ""; for (let i = 0; i < 30 && state !== "FINISHED"; i++) { await wait(10e3); state = (await call("GET", box.id, { fields: "status_code" }, t)).status_code; if (state === "ERROR" || state === "EXPIRED") throw new Error("Instagram couldn’t use this video. Check that it’s an upright MP4."); }
    if (state !== "FINISHED") throw new Error("Instagram is still working on the video. It will try again in an hour."); await call("POST", ig + "/media_publish", { creation_id: box.id }, t); log("Copied one video to Instagram.");
  }
  return list.length;
}
if (import.meta.url === `file://${process.argv[1]}`) {
  if (!process.env.META_TOKEN) { console.log("The helper is off: there’s no META_TOKEN secret yet."); process.exit(0); }
  run({ token: process.env.META_TOKEN }).catch((e) => { console.error(e.message); process.exit(1); });
}
