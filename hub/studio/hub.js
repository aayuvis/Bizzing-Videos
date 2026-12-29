/* The screens: Plan, Videos, Results, Set up. */
"use strict";
const DAY = 864e5, PLACES = [["yt", "YouTube"], ["fb", "Facebook"], ["ig", "Instagram"]];
let P = null, videos = [], busy = "", sure = false, view = "all", tab = "plan", picked = "", choose = null, asked = null, looks = null, lastProblem = "";
const subject = (k) => P.subjects[k] ?? P.subjects.film;

/* ---------- where each video is ---------- */
const sent = (v, k) => keep.json("sent")[v.id]?.[k], BY_HAND = "by-hand", remember = (v, k, id) => { const s = keep.json("sent"); (s[v.id] ??= {})[k] = id; keep.put("sent", s); };
const firstLine = (t) => same((t ?? "").split("\n")[0]);
function on(v, k) {
  if (k === "yt") { const o = tube.find((x) => x.id === sent(v, "yt") || x.snippet.tags?.includes(MARK + v.id)) ?? tube.find((x) => same(x.snippet.title) === same(v.title)); if (!o) return channel ? null : sent(v, "yt") ? { state: "sent" } : null; const at = Date.parse(o.status.publishAt ?? "") || 0; return { state: at > Date.now() ? "planned" : o.status.privacyStatus === "public" || at ? "live" : "private", at, url: "https://studio.youtube.com/video/" + encodeURIComponent(o.id) + "/edit", o }; }
  if (k === "fb") { const o = fbVideos.find((x) => x.id === sent(v, "fb") || same(x.title) === same(v.title) || firstLine(x.description) === same(v.title)); if (!o) return sent(v, "fb") ? { state: "sent" } : null; const t = o.scheduled_publish_time, at = t ? (/^\d+$/.test(t) ? t * 1000 : Date.parse(t)) : 0; return { state: at > Date.now() ? "planned" : "live", at, url: o.permalink_url ? new URL(o.permalink_url, "https://www.facebook.com").href : "https://business.facebook.com/latest/posts", o }; }
  const o = gram.find((x) => firstLine(x.caption) === same(v.title)); return o ? { state: "live", url: o.permalink, o } : sent(v, "ig") ? { state: "sent" } : null;
}
const wants = (v, k) => v.to.includes(k), started = (v) => ["yt", "fb"].some((k) => on(v, k));
/** The day a video goes out. A video already sent somewhere keeps that day everywhere else. */
const setDay = (v) => { const a = ["yt", "fb"].map((k) => on(v, k)?.at).find((x) => x > Date.now()); return a ? new Date(a) : null; };
const missing = (v) => ["yt", "fb"].filter((k) => wants(v, k) && !on(v, k) && (k === "yt" ? channel : fb));
const waiting = () => videos.filter((v) => can(v) && v.pick !== "no" && (missing(v).length || (!channel && !fb && !started(v) && v.to.length))), unsaved = () => videos.filter((v) => can(v) && !inDrive(v));

/* ---------- the week: every weekday has its subject ---------- */
const clock = () => (keep.get("time") || "16:00").split(":").map(Number), startDay = () => { const [y, m, d] = ($("from").value || ymd(new Date())).split("-").map(Number), a = new Date(y, m - 1, d), now = new Date(); now.setHours(0, 0, 0, 0); return a < now ? now : a; };
const at = (day) => { const [h, n] = clock(), d = new Date(day); d.setHours(h, n, 0, 0); return d; };
/** A video with its own day (New Year, say) whose day has gone. It never slides to another day by itself: a person picks. */
const late = (v) => v.pick === "plan" && !!v.day && !setDay(v) && at(v.day + "T00:00") <= Date.now() + 20 * 60e3;
/** Gives every waiting video a day: its own if it has one, else the next free day that belongs to its subject. */
function diary() {
  const days = new Map(), day0 = startDay(), put = (d, v, state) => { const k = ymd(d); days.set(k, [...(days.get(k) ?? []), { v, state }]); };
  for (const v of videos) { const d = setDay(v); if (d) put(d, v, "planned"); }
  for (const o of tube) { const t = Date.parse(o.status.publishAt ?? ""); if (t > Date.now() && !videos.some((v) => on(v, "yt")?.o === o)) put(new Date(t), { title: o.snippet.title, subject: null, other: true }, "planned"); }
  const plan = new Map(), soon = Date.now() + 20 * 60e3;
  for (const v of waiting()) { if (v.pick === "now") { plan.set(v, null); continue; } const d = setDay(v); if (d) { plan.set(v, d); continue; } if (v.day && at(v.day + "T00:00") > soon) { plan.set(v, at(v.day + "T00:00")); put(at(v.day + "T00:00"), v, "next"); } }
  for (const v of waiting()) { if (plan.has(v) || late(v)) continue; for (let i = 0; i < 400; i++) { const d = at(new Date(day0.getFullYear(), day0.getMonth(), day0.getDate() + i)); if (d < soon || days.has(ymd(d)) || P.week[d.getDay()] !== v.subject && !(v.kind === "film" && d.getDay() === 0)) continue; plan.set(v, d); put(d, v, "next"); break; } }
  return { days, plan };
}
const styleLine = (k) => { const s = looks?.subjects.find((x) => x.id === k); return s ? ` Style: ${s.styles.map((x) => `${x.name} (${x.when.toLowerCase().replace("india", "India")})`).join(" or ")}.` : ""; };
const request = (k, title, note) => `Make a Bizzing Hive video. Subject: ${subject(k).name}. Idea: ${title}${/[.?!]$/.test(title) ? "" : "."}${note ? " " + note : ""}${styleLine(k)} Follow hub/README.md: check every fact, write it the way a person would tell it, show me the script and stills, then render it and send it to the Studio page.`;

/** The long lessons, one each Sunday. Each says what a child can do afterwards, and borrows the styles of its own subject. */
const made = (l) => videos.find((v) => same(v.title) === same(l.title) || v.idea === l.title), lessonIdea = (l) => [l.title, `It’s a long lesson, 7 to 9 minutes, for ${l.grades[0].toLowerCase() + l.grades.slice(1)}, and it goes out on ${new Date(l.day + "T00:00").toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })}. Afterwards a child can ${l.can}. ${l.note} Its subject is ${subject(l.subject).name}.${styleLine(l.subject)}`];
const nextLesson = (day) => { const todo = (P.lessons ?? []).filter((l) => !made(l)); return todo.find((l) => l.day === day) ?? todo.find((l) => l.day < day); };

/* ---------- pictures and players ---------- */
function cover(v) {
  const s = v.subject ? subject(v.subject) : { colour: "#d9cfe6", name: "" }, i = el("img", { alt: "", className: "pic", loading: "lazy", hidden: !v.cover }), box = el("div", { className: "cover " + (v.kind === "film" ? "wide" : "tall") }, i); box.style.setProperty("--c", s.colour); if (v.cover) i.src = GIT + v.cover;
  return box;
}
async function play(v) { try { v.pct = 1; v.doing = "Getting the video"; paint(); const b = await film(v, (p) => bar(v, p)); v.src ??= URL.createObjectURL(b); } catch (e) { say(e.message); } v.pct = null; v.doing = ""; paint(); }
const bar = (v, p) => { v.pct = p; const b = document.querySelector(`[data-id="${CSS.escape(v.id)}"] progress`); if (b) b.value = p; };
/** Only words the person really changed are kept, and only for the video they changed them on: a new cut brings its own words. */
const WORDS = ["title", "desc", "caption", "day"], saveEdits = (v) => { if (v.own) return; const e = keep.json("edits"); e[v.id] = { cut: v.sha256, pick: v.pick, to: v.to, kids: v.kids, ...Object.fromEntries(WORDS.filter((k) => (v[k] ?? "") !== (v.card[k] ?? "")).map((k) => [k, v[k] ?? ""])) }; keep.put("edits", e); };
async function share(v) {
  copy(words(v), "Words copied. Paste them into Instagram.");
  if (!v.blob) { await play(v); if (!v.blob) return; return say("Ready. Tap Share again."); }     // a phone only opens Share straight after a tap
  const f = new File([v.blob], v.id + ".mp4", { type: "video/mp4" });
  if (navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); remember(v, "ig", "shared"); paint(); } catch (e) { if (e.name !== "AbortError") say("Your phone didn’t open Share. Use Save to this device, then post it from Instagram."); } } else { save(v); say("Saved to this device, and the words are copied. Open Instagram and post it."); }
}
const save = (v) => { const a = el("a", { href: URL.createObjectURL(v.blob), download: v.id + ".mp4" }); a.click(); };

/* ---------- painting ---------- */
const chip = (k) => { const c = el("span", { className: "chip", textContent: subject(k).name }); c.style.setProperty("--c", subject(k).colour); return c; };
const STATE = { live: "posted", planned: "scheduled", private: "private", sent: "sent" };
function places(v, date) {
  return el("ul", { className: "places" }, el("li", { className: inDrive(v) ? "ok" : "" }, "Drive" + (v.doing ? "" : inDrive(v) ? ": saved" : token.drive ? ": saves when you send" : ": not connected")), ...PLACES.filter(([k]) => wants(v, k) || on(v, k)).map(([k, n]) => {
    const o = on(v, k), out = v.doing ? "" : o ? STATE[o.state] : k === "ig" ? "follows Facebook" : !(k === "yt" ? channel : fb) ? "not connected" : v.pick === "no" ? "not picked" : late(v) ? "needs a new day" : date === null ? "goes out now" : "ready";
    return el("li", { className: o ? "ok" : "" }, n + (out ? ": " + out : ""));
  }));
}
/** Where a set of videos would go now, in words. The channel's handle is there so nobody posts to the wrong one. */
const NAMES = PLACES.filter(([k]) => k !== "ig"), goesTo = (w) => { const t = NAMES.filter(([k]) => w.some((v) => missing(v).includes(k))).map(([, n]) => n).join(" and "); return [t, channel?.handle ? t.replace("YouTube", `YouTube (${channel.handle})`) : t]; };
/** Connects in one tap if this device has done it before; the first time, the steps are in Set up. */
const quick = (k) => (goodId(clientId()) && (k !== "drive" || keep.get("drive-home")) ? go(k) : steps(k));
function steps(k) { show("setup"); $("steps-" + k).open = true; $("acc-" + k).scrollIntoView({ block: "start" }); }
/** What to do now: a heading, a line, the main button and a second one. Posting never waits for Drive. */
function nextStep(d) {
  const w = [...d.plan.keys()], now = w.filter((v) => d.plan.get(v) === null), later = w.filter((v) => d.plan.get(v)), dates = later.map((v) => +d.plan.get(v)).sort((a, b) => a - b), u = unsaved();
  if (busy) return ["Working on it", "Keep this page open until it says Done. " + busy, null];
  const toDrive = !token.drive ? ["Connect Google Drive", () => quick("drive")] : u.length ? [`Save ${count(u.length)} to Drive`, saveAll] : null;
  if (!channel && !fb) return ["Connect YouTube to post", `${count(w.length)} ready. Connect once and this page posts them all. To post one without connecting, open Videos.`, ["Connect YouTube", () => quick("yt")], toDrive];
  if (w.length) {
    const [to, where] = goesTo(w);
    return [[now.length && `Post ${count(now.length)} now`, later.length && `${now.length ? "schedule" : "Schedule"} ${count(later.length)}`].filter(Boolean).join(", "), [`Goes to ${token.drive ? "your Drive, then " : ""}${where}.`, now.length && `${count(now.length)} will be public straight away.`, later.length && (later.length === 1 ? `Goes out ${when(dates[0])}.` : `One a day, ${when(dates[0])} to ${when(dates.at(-1))}.`)].concat(token.drive ? "" : "Connect Drive first to keep a copy there too.").filter(Boolean).join(" "), [sure === true ? `Yes, send to ${to}` : "Send", () => send()], toDrive];
  }
  if (toDrive) return token.drive ? [`Save ${count(u.length)} to your Drive`, `One file each, in “${FOLDER}”, in the Drive of ${keep.get("drive-home")}.`, ["Save", saveAll]] : ["Connect Google Drive", "Each finished video is saved there as one file.", ["Connect", () => quick("drive")]];
  const gap = gaps(d)[0]; if (gap) return [`Next to make: ${subject(gap.k).name}`, `${gap.date.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })} has no video yet.`, ["Copy the request for Claude", () => copy(request(gap.k, ...gap.idea), "Copied. Paste it into the Bizzing Videos chat.")]];
  return ["All set", "The next two weeks are full.", null];
}
function gaps(d) {
  const used = {}, out = [], day0 = new Date(); for (let i = 0; i < 14; i++) { const date = at(new Date(day0.getFullYear(), day0.getMonth(), day0.getDate() + i)), k = P.week[date.getDay()]; if (date < Date.now() || d.days.has(ymd(date))) continue; const lesson = k === "film" && nextLesson(ymd(date)); if (lesson) { out.push({ date, k, idea: lessonIdea(lesson), lesson }); continue; } const list = P.ideas[k].filter(([t]) => !videos.some((v) => same(v.title) === same(t) || v.idea === t)); const n = used[k] = (used[k] ?? -1) + 1; if (list.length) out.push({ date, k, idea: list[n % list.length] }); } return out;
}
function paint() {
  if (!P) return; const d = diary(), had = document.activeElement?.dataset?.f, [h, p, b, b2] = nextStep(d);
  $("who").textContent = [channel && channel.name, token.drive && "Drive", fb && "Facebook", fb?.ig && "Instagram"].filter(Boolean).join(" · ") || "Not connected";
  $("next").hidden = tab === "setup" || tab === "results" || tab === "styles"; $("next").replaceChildren(el("div", {}, el("h2", { textContent: h }), el("p", { textContent: p })), b ? el("button", { className: "go", textContent: b[0], onclick: b[1], data: { f: "next" } }) : "", b2 ? el("button", { textContent: b2[0], onclick: b2[1], data: { f: "next2" } }) : "");
  if (tab === "plan") paintPlan(d); if (tab === "videos") paintVideos(d); if (tab === "styles") paintStyles(); if (tab === "setup") paintSetup();
  if (had) document.querySelector(`[data-f="${CSS.escape(had)}"]`)?.focus({ preventScroll: true });
}
function paintPlan(d) {
  const holes = gaps(d), t = new Date(), rows = [];
  for (let i = 0; i < 14; i++) {
    const date = new Date(t.getFullYear(), t.getMonth(), t.getDate() + i), k = P.week[date.getDay()], has = d.days.get(ymd(date)) ?? [], hole = holes.find((g) => ymd(g.date) === ymd(date)), label = el("div", { className: "date" }, el("b", { textContent: i === 0 ? "Today" : i === 1 ? "Tomorrow" : date.toLocaleDateString("en-US", { weekday: "long" }) }), el("span", { textContent: date.toLocaleDateString("en-US", { month: "short", day: "numeric" }) }));
    const row = el("article", { className: "day" + (has.length ? " full" : ""), data: { day: ymd(date) } }, label);
    if (has.length) for (const { v, state } of has) row.append(cover(v), el("div", {}, v.subject ? chip(v.subject) : "", el("h3", { textContent: v.title }), el("p", { className: "st", textContent: (state === "planned" ? "Scheduled" : "Ready to send") + (v.other ? "" : ", " + length(v.sec)) }), v.other ? "" : places(v, date)));
    else { const e = el("div", { className: "cover empty" }); e.style.setProperty("--c", subject(k).colour); row.append(e, el("div", {}, chip(k), el("h3", { textContent: hole ? hole.idea[0] : i === 0 ? "Nothing planned for today" : "Pick an idea below" }), el("p", { className: "hint", textContent: hole?.lesson ? `Long lesson. ${hole.lesson.grades}. Afterwards a child can ${hole.lesson.can}.` : hole ? hole.idea[1] : "" }), hole ? el("button", { textContent: "Copy the request for Claude", data: { f: "ask" + i }, onclick: () => copy(request(hole.k, ...hole.idea), "Copied. Paste it into the Bizzing Videos chat.") }) : "")); }
    rows.push(row);
  }
  $("days").replaceChildren(...rows);
  $("lessons").replaceChildren(...(P.lessons ?? []).map((l) => el("article", { className: "lesson" }, el("div", { className: "date" }, el("b", { textContent: new Date(l.day + "T00:00").toLocaleDateString("en-US", { month: "short", day: "numeric" }) }), el("span", { textContent: "Sunday" })), el("div", {}, chip(l.subject), " ", el("span", { className: "hint", textContent: l.grades }), el("h3", { textContent: l.title }), el("p", { textContent: `Afterwards a child can ${l.can}.` }), el("p", { className: "hint", textContent: l.note })), made(l) ? el("p", { className: "st", textContent: "Made" }) : el("button", { textContent: "Copy the request", aria: { label: "Copy the request for " + l.title }, data: { f: "lesson" + l.day }, onclick: () => copy(request("film", ...lessonIdea(l)), "Copied. Paste it into the Bizzing Videos chat.") }))));
}
const look = (pic, name, line) => el("figure", {}, el("img", { src: `styles/${pic}.webp`, alt: "", width: 360, height: 450, loading: "lazy" }), el("figcaption", {}, el("b", { textContent: name }), el("span", { textContent: line })));
function paintStyles() {
  if (!looks) return $("looks").replaceChildren(el("p", { textContent: "The styles didn’t load. Reload the page." }));
  const group = (title, ...kids) => el("section", { className: "looks" }, el("h2", { textContent: title }), el("div", {}, ...kids));
  $("looks").replaceChildren(...looks.subjects.map((s) => group(s.name, ...s.styles.map((x) => look(x.pic, x.name, x.when)))), group("The eight Indian folk arts", ...looks.arts.map((a) => look(a.pic, a.name, a.place))), el("p", { textContent: "The place in the story picks the art. Every video names the art and its region." }));
}
function paintVideos(d) {
  const all = videos.filter((v) => ({ all: true, waiting: waiting().includes(v), sent: started(v) })[view] ?? v.subject === view), used = [...new Set(videos.map((v) => v.subject))];
  $("views").replaceChildren(...[["all", "All"], ["waiting", "Ready to send"], ["sent", "Sent"], ...used.map((k) => [k, subject(k).name])].map(([k, t]) => el("button", { textContent: t, data: { f: "v-" + k }, aria: { pressed: view === k }, onclick: () => { view = k; paint(); } })));
  $("list").replaceChildren(...(all.length ? all.map((v) => card(v, d)) : [el("p", { className: "none", textContent: "Nothing here yet. Copy a request from Plan and paste it into the Bizzing Videos chat." })]));
}
/** The button on a single video. The first tap asks, the second sends that one and nothing else. */
const ask = (v) => { sure = v.id; paint(); say("Tap once more to confirm."); setTimeout(() => { if (!busy && sure === v.id) { sure = false; paint(); } }, 9000); };
function one(v, date) {
  if (!channel && !fb) return el("div", { className: "row" }, el("button", { className: "go", textContent: "Connect YouTube to post this", data: { f: v.id + "go" }, onclick: () => quick("yt") }));
  const [to, where] = goesTo([v]); if (!to) return ""; const t = date ? `schedule on ${where} for ${when(date)}` : `post to ${where} now`;
  return el("div", { className: "row" }, el("button", { className: "go", textContent: sure === v.id ? "Yes, " + t : t[0].toUpperCase() + t.slice(1), data: { f: v.id + "go" }, onclick: () => (sure === v.id ? send(v) : ask(v)) }));
}
function card(v, d) {
  const s = subject(v.subject), date = d.plan.get(v), locked = started(v), box = el("article", { className: "vid", data: { id: v.id } }), line = v.doing || (!can(v) ? (token.drive ? "Not in this Drive, and no longer in git" : "Saved in your Drive. Connect it to use this video.") : setDay(v) ? "Goes out " + when(setDay(v)) : locked ? "Posted" : v.pick === "no" ? "Not picked" : date === null ? "Goes out as soon as you send" : date ? "Goes out " + when(date) : late(v) ? `Its day, ${new Date(v.day + "T00:00").toLocaleDateString("en-US", { month: "long", day: "numeric" })}, has passed. Pick a new day below, or post it now.` : "Pick where it should go");
  const body = el("div", {}, chip(v.subject), el("h3", { textContent: v.title }), el("p", { className: "st", textContent: line }), places(v, date)); if (v.pct != null) body.append(el("progress", { max: 100, value: v.pct, aria: { label: v.doing || "Progress" } }));
  if (!busy && can(v)) {
    if (!locked) body.append(el("div", { className: "seg", role: "group", aria: { label: "When to post " + v.title } }, ...[["now", "Post now"], ["plan", "Schedule"], ["no", "Not yet"]].map(([k, t]) => el("button", { textContent: t, data: { f: v.id + k }, aria: { pressed: v.pick === k }, onclick: () => { v.pick = k; sure = false; saveEdits(v); if (k === "now" && (channel || fb)) return ask(v); paint(); } }))), v.pick !== "no" && date !== undefined ? one(v, date) : "");
    const more = [!v.src && el("button", { textContent: "Watch", data: { f: v.id + "w" }, onclick: () => play(v) }), wants(v, "ig") && on(v, "ig")?.state !== "live" && el("button", { textContent: "Share to Instagram", data: { f: v.id + "ig" }, onclick: () => share(v) }), v.src && el("button", { textContent: "Save to this device", data: { f: v.id + "s" }, onclick: () => save(v) }), wants(v, "yt") && !on(v, "yt") && el("button", { textContent: "Post it on YouTube yourself", data: { f: v.id + "hand" }, onclick: () => byHand(v) }), inDrive(v) && link("https://drive.google.com/file/d/" + encodeURIComponent(inDrive(v).id) + "/view", "Open in Drive"), ...PLACES.map(([k, n]) => { const o = on(v, k); return o?.url && link(o.url, "Open in " + (k === "yt" ? "YouTube Studio" : n)); })].filter(Boolean);
    body.append(el("div", { className: "row" }, ...more), details(v, s, locked));
  }
  box.append(v.src ? el("video", { src: v.src, controls: true, playsInline: true, className: v.kind === "film" ? "wide" : "tall" }) : cover(v), body); return box;
}
const field = (label, input) => el("label", {}, label, input);
function details(v, s, locked) {
  const set = (k, x, again) => { v[k] = x; saveEdits(v); if (again) { sure = false; paint(); } }, box = el("details", { open: !!v.open, ontoggle: (e) => { v.open = e.target.open; } }, el("summary", { textContent: locked ? "See the words" : "See or change the words, day and places" }));
  if (!locked) box.append(el("fieldset", {}, el("legend", { textContent: "Post it on" }), ...PLACES.map(([k, n]) => el("label", { className: "ck" }, el("input", { type: "checkbox", checked: wants(v, k), data: { f: v.id + "to" + k }, onchange: (e) => set("to", e.target.checked ? [...v.to, k] : v.to.filter((x) => x !== k), true) }), n))), v.pick === "plan" ? field(`Its day (leave empty for the next free ${v.kind === "film" ? "Sunday" : new Date(2024, 0, 7 + P.week.indexOf(v.subject)).toLocaleDateString("en-US", { weekday: "long" })})`, el("input", { type: "date", value: v.day ?? "", min: ymd(new Date()), onchange: (e) => set("day", e.target.value, true) })) : "");
  box.append(field("Title", el("input", { value: v.title, maxLength: 100, readOnly: locked, onchange: (e) => set("title", e.target.value.trim() || v.title, true) })), field("YouTube description", el("textarea", { value: v.desc, rows: 7, readOnly: locked, onchange: (e) => set("desc", e.target.value) })), field("Facebook and Instagram words, for parents", el("textarea", { value: v.caption, rows: 4, readOnly: locked, onchange: (e) => set("caption", e.target.value) })),
    locked ? "" : el("label", { className: "ck" }, el("input", { type: "checkbox", checked: v.kids, onchange: (e) => set("kids", e.target.checked) }), "Made for kids (YouTube turns off comments and personal ads)"), el("p", { className: "hint", textContent: `Playlist: ${s.list}. Ends with: Like the video? Visit bizzinghive.com.${v.kind === "film" ? "" : " Instagram shows its own small AI label, because Meta requires it for AI voices."}` }));
  return box;
}
async function saveAll() {
  if (busy) return; const w = unsaved(); let done = 0, trouble = ""; busy = `0 of ${w.length} saved.`;
  for (const v of w) { v.doing = "Saving to your Drive"; v.pct = 0; paint(); try { await saveToDrive(v, (p) => bar(v, p)); busy = `${++done} of ${w.length} saved.`; letGo(v); } catch (e) { trouble = lastProblem = e.message; } v.doing = ""; v.pct = null; if (trouble) break; }
  busy = ""; paint(); say(trouble ? `${count(done)} saved, then it stopped. ${trouble}` : `Done. ${count(done)} saved in “${FOLDER}”.`, !!trouble);
}

/* ---------- send ---------- */
/** Nine videos are half a gigabyte: too much for a phone to hold at once. A video that can be fetched again isn’t kept. */
const letGo = (v) => { if (!v.own && !v.src && (inDrive(v) || v.parts?.length)) v.blob = null; };
/** For each video: fetch it once, save it to Drive if Drive is connected, then post it. */
async function send(only) {
  if (busy) return; const d = diary(), w = [...d.plan.entries()].filter(([v]) => !only || v === only).sort((a, b) => (a[1] ?? 0) - (b[1] ?? 0)); if (!w.length) return;
  if (!only && sure !== true) { sure = true; paint(); setTimeout(() => { if (!busy && sure === true) { sure = false; paint(); } }, 9000); return say("Tap once more to confirm."); }
  sure = false; busy = `0 of ${w.length} done.`; let done = 0, trouble = ""; const notes = [];
  for (const [v, date] of w) {
    try {
      v.pct = 0; v.doing = "Getting the video"; paint(); const b = await film(v, (p) => bar(v, p)); if (!v.coverBlob && v.cover) v.coverBlob = await gitFile(v.cover).catch(() => null);
      if (token.drive && !inDrive(v)) { v.pct = 0; v.doing = "Saving to your Drive"; paint(); try { await saveToDrive(v, (p) => bar(v, p)); } catch (e) { lastProblem = e.message; notes.push(`“${v.title}” isn’t in Drive yet: ${e.message}`); } }
      for (const k of missing(v)) { v.pct = 0; v.doing = "Sending to " + (k === "yt" ? "YouTube" : "Facebook"); paint(); const r = await (k === "yt" ? toYouTube : toFacebook)(v, subject(v.subject), b, date, (p) => bar(v, p)); remember(v, k, r.id); notes.push(...r.notes.map((n) => `“${v.title}”: ${n}.`)); }
      done++; busy = `${done} of ${w.length} done.`; letGo(v);
    } catch (e) { trouble = e.message; }
    v.pct = null; v.doing = ""; if (trouble) break;
  }
  busy = ""; paint(); say(trouble ? (w.length > 1 ? `${count(done)} sent, then it stopped. ` : "It wasn’t sent. ") + trouble : ["Done. " + count(done) + (token.drive && w.every(([v]) => inDrive(v)) ? " saved in Drive and sent." : " sent."), ...notes].join(" "), !!trouble || !!notes.length);
}
window.addEventListener("beforeunload", (e) => { if (busy) e.preventDefault(); });

/* ---------- two windows: sign-in refused, and posting without connecting ---------- */
function sheet(title, ...kids) { document.querySelector("dialog")?.remove(); const d = el("dialog", { onclose: () => d.remove() }, el("h2", { textContent: title }), ...kids, el("div", { className: "row" }, el("button", { textContent: "Close", onclick: () => d.close() }))); document.body.append(d); d.showModal(); return d; }
function whyNot(k, e) {
  hush(); const d = sheet(e ? "Google didn’t let this page in" : "What did Google say?", el("p", { textContent: (e ? e.message + " What did Google’s window say? " : "") + "Tap the line that matches to see the fix." }),
    ...REFUSALS.map(([t, fix, to, addr]) => el("details", {}, el("summary", { textContent: t }), el("p", { textContent: fix }), addr ? address(location.origin) : "", to ? link(cloud(to[0]), to[1]) : "")),
    el("p", { className: "hint", textContent: "Something else? Copy what the window said and paste it into the Bizzing Videos chat." }),
    el("div", { className: "row" }, el("button", { className: "go", textContent: "Try again", onclick: () => { d.close(); go(k, true); } }), k === "yt" && videos.some(can) ? el("button", { textContent: "Post without connecting", onclick: () => { d.close(); view = "all"; show("videos"); } }) : ""));
}
/** Google says the service is switched off. This opens the right switch, then keeps asking, so nobody has to sign in twice. */
function switchOn(k, again) {
  hush(); const [name, api] = SERVICE[k]; let over = false, asking = false;
  const note = el("p", { className: "st", textContent: "Leave this open. It checks every ten seconds and carries on by itself." }); note.setAttribute("role", "status");
  const check = async (tap) => { if (over || asking) return; asking = true; if (tap) note.textContent = "Checking"; try { const ok = await again(); over = true; d.close(); landed(k, ok); } catch (e) { if (!e.off) { over = true; d.close(); paint(); oops(e); } else if (tap) note.textContent = "Still off. After you press Enable, Google can take up to five minutes. This keeps checking."; } asking = false; };
  const d = sheet(`Switch on the ${name}`, el("p", { textContent: `You’re signed in. Google just needs the ${name} switched on for this tool.` }), el("ol", {},
    el("li", {}, el("p", { textContent: "Open the page. It goes straight to the right project." }), link(cloud("apis/library/" + api), "Open the " + name + " page", "b go")),
    el("li", {}, el("p", { textContent: "Check the round picture in the top right corner is your own Gmail. If Google says you need more access, it’s the wrong account." }), el("details", {}, el("summary", { textContent: "It asks which project" }), el("p", { textContent: WHICH(project()) }))),
    el("li", {}, el("p", {}, ...marked("Press the blue *Enable* button. It’s on when the button says *Manage*."))),
    el("li", {}, el("p", { textContent: "Come back to this page." }), el("button", { textContent: "Check now", onclick: () => check(true) }))), note);
  const t = setInterval(() => !document.hidden && check(), 10000); d.addEventListener("close", () => { over = true; clearInterval(t); });
}
/** Needs no Google set-up: the file, the words and YouTube’s own upload page. */
function byHand(v) {
  const date = diary().plan.get(v), got = el("button", { className: "go", textContent: "Save the video", onclick: async () => { got.disabled = true; got.textContent = "Getting the video"; try { await film(v, (p) => { got.textContent = `Getting the video, ${Math.round(p)}%`; }); save(v); got.textContent = "Saved. Save again"; } catch (e) { got.textContent = "Save the video"; oops(e); } got.disabled = false; } });
  const d = sheet(`Post “${v.title}” yourself`, el("ol", {},
    el("li", {}, el("p", { textContent: "Save the video to this device." }), got),
    el("li", {}, el("p", { textContent: "Open YouTube, check it’s the Bizzing Hive channel, and choose the file you saved." }), link("https://www.youtube.com/upload", "Open YouTube")),
    el("li", {}, el("p", { textContent: "Paste the words. For the audience, pick " + (v.kids ? "“Yes, it’s made for kids”." : "“No, it’s not made for kids”.") }), el("div", { className: "row" }, el("button", { textContent: "Copy the title", onclick: () => copy(tidy(v.title), "Title copied.") }), el("button", { textContent: "Copy the description", onclick: () => copy(tidy(v.desc), "Description copied.") }))),
    el("li", {}, el("p", { textContent: date ? `Under Visibility pick Schedule, ${when(date)}. Or pick Public to post it now.` : "Under Visibility pick Public." }))),
    el("div", { className: "row" }, el("button", { textContent: "I’ve posted it", onclick: () => { remember(v, "yt", BY_HAND); d.close(); paint(); say("Marked as posted."); } })));
}

/* ---------- set up ---------- */
const step = (title, how, ...links) => el("li", {}, el("h3", { textContent: title }), el("p", { textContent: how }), el("div", { className: "row" }, ...links));
const address = (t) => el("p", { className: "copy" }, el("code", { textContent: t }), el("button", { textContent: "Copy", onclick: () => copy(t) }));
function account(k, name, use, state, acts, first, steps, after = "") {
  const det = el("details", { open: $("steps-" + k)?.open ?? (k === "drive" && !keep.get("drive-home")), id: "steps-" + k }, el("summary", { textContent: first }), el("ol", {}, ...steps), after);
  return el("section", { className: "acc" + (state ? " on" : ""), id: "acc-" + k }, el("div", { className: "head" }, state?.pic ? el("img", { src: state.pic, alt: "", width: 48, height: 48, referrerPolicy: "no-referrer" }) : "", el("div", {}, el("h2", { textContent: name }), el("p", { className: "st", textContent: state ? state.text : use }))), el("div", { className: "row" }, ...acts), det);
}
const idBox = (id, label, value, hint, save_) => el("div", {}, el("label", { htmlFor: id, textContent: label }), el("input", { id, value, autocomplete: "off", spellcheck: false, data: { f: id }, onchange: (e) => save_(e.target.value.trim()) }), el("p", { className: "hint", textContent: hint }));
async function go(k, change) {
  const old = ["cid", "cid2"].map((i) => $(i)?.value.trim()).find((x) => x && x !== clientId()); if (old && k !== "fb") keep.set("client", old); const app = $("aid")?.value.trim(); if (app && k === "fb") keep.set("meta-app", app);
  if (k === "drive" && !goodId(clientId())) { steps(k); return say("These steps come first. They’re done once."); }
  try {
    if (k === "fb") { const t = await metaSignIn(), l = await loadPages(t); if (l.length > 1) { choose = l; paint(); return $("acc-fb").scrollIntoView({ block: "start" }); } fb = l[0]; await loadMeta(); } else if (k === "yt") { await signIn(k, change); await loadChannel(); } else return landed(k, await pickDrive(change));
    landed(k, true);
  } catch (e) { lastProblem = e.message; paint(); if (e.refused) whyNot(k, e); else if (e.off) switchOn(k, e.again ?? (() => loadChannel().then(() => true))); else oops(e); }
}
/** Connected, or, for a Drive this device hasn't seen before, waiting for a yes. */
function landed(k, ok) {
  paint(); if (!ok) return $("acc-drive").scrollIntoView({ block: "start" });
  say(k === "fb" ? `Connected to ${fb.name}.` : k === "yt" ? `Connected to ${channel.name}${channel.handle ? ", " + channel.handle : ""}.` : `Connected to the Drive of ${keep.get("drive-home")}.`);
}
/** The first time, and whenever the account changes, it asks before anything is saved. After that, no other account gets in. */
async function pickDrive(change) { asked = null; token.drive = ""; await signIn("drive", change || !keep.get("drive-home")); const t = token.drive; token.drive = ""; return enterDrive(t, change); }
/** Nothing counts as connected until Google has answered. Before that, a switched-off service looked like an open Drive. */
async function enterDrive(t, change) {
  const home = keep.get("drive-home"); let a; try { a = await aboutDrive(t); } catch (e) { throw Object.assign(e, { again: () => enterDrive(t, change) }); }
  if (a.who === home) { await openDrive(t, a.room); return true; }
  if (home && !change) throw new Error(`That’s the Drive of ${a.who}. Your videos go to ${home}. Connect again and pick that one.`);
  asked = { who: a.who, room: a.room, t }; return false;
}
async function openDrive(t, free) { token.drive = t; try { await loadDrive(); room = free; } catch (e) { token.drive = ""; throw e; } }
async function useDrive() { const { who, t, room: free } = asked; asked = null; try { await openDrive(t, free); keep.set("drive-home", who); openStep = null; landed("drive", true); } catch (e) { lastProblem = e.message; paint(); oops(e); } }
const space = () => { const need = total(unsaved()); return room === Infinity ? "" : need > room ? ` It has ${size(room)} free, and the videos still to save need ${size(need)}. Make space, or get more at one.google.com/storage.` : ` ${size(room)} free.`; };
function paintSetup() {
  if (["cid", "cid2", "aid"].includes(document.activeElement?.id)) return;
  const origin = location.origin, back = new URL("signed-in.html", location.href).href, id = clientId(), con = (k, on_, t) => [el("button", { className: on_ ? "" : "go", textContent: on_ ? "Switch " + t : "Connect " + t, data: { f: "go-" + k }, onclick: () => go(k, !!on_) })];
  const gid = (box) => idBox(box, "Google Client ID", id, id ? "Found on this device. It’s the same one Uprooters Studio uses." : "It’s a name for this tool, not a password. Never paste a “client secret” here.", (t) => { if (/^GOCSPX/i.test(t)) { $(box).value = ""; return say("That’s the client secret. Don’t share it. Copy the Client ID instead."); } keep.set("client", t); if (goodId(t)) { gsi().catch(() => {}); openStep = null; } else if (t) say("That doesn’t look like a Client ID. It ends in .apps.googleusercontent.com."); setTimeout(paint); });
  $("accounts").replaceChildren(
    account("yt", "YouTube", "Where the videos are posted, one playlist for each subject.", channel && { pic: channel.pic, text: `Connected to ${channel.name}${channel.handle ? ", " + channel.handle : ""}. Wrong channel? Press Switch channel.` }, con("yt", channel, channel ? "channel" : "YouTube"), "First time? Do these steps", [
      step("Make the Bizzing Hive channel", "Sign in to YouTube with your personal account. Press Create a channel and call it Bizzing Hive. It sits beside your own channel. The handle can be anything: this page follows the channel you pick, and shows its handle before you send.", link("https://www.youtube.com/channel_switcher", "Open YouTube channels")),
      step("Switch on the free services", "Use the same Google project as Uprooters Studio. Open each link and press Enable.", link(cloud("apis/library/youtube.googleapis.com"), "YouTube Data API"), link(cloud("apis/library/youtubeanalytics.googleapis.com"), "YouTube Analytics API"), link(cloud("apis/library/drive.googleapis.com"), "Google Drive API")),
      step("Let your Gmail in", "Open Audience. Under Test users, add the Gmail address you use for YouTube and Drive, if it isn’t there.", link(cloud("auth/audience"), "Open Audience")),
      el("li", {}, el("h3", { textContent: "Check the Client ID" }), gid("cid"), el("p", { className: "hint", textContent: "No Client ID yet? Create one as a Web application and add this address under Authorized JavaScript origins:" }), address(origin), link(cloud("auth/clients"), "Open Google clients")),
      step("Press Connect YouTube", "Pick the Bizzing Hive channel, not your own name. Google will say it hasn’t checked this app. It’s your app, so press Continue."),
    ]),
    account("drive", "Google Drive", "Where each finished video is saved, as one file.", token.drive && { text: `Connected to the Drive of ${keep.get("drive-home")}. ${count(Object.keys(saved).length)} saved.${space()}` }, asked ? [el("p", { className: "ask" }, "Save your videos in the Drive of ", el("b", { textContent: asked.who }), "?"), el("button", { className: "go", textContent: "Yes, save here", data: { f: "driveyes" }, onclick: useDrive }), el("button", { textContent: "No, pick another", data: { f: "driveno" }, onclick: () => go("drive", true) })] : [...con("drive", token.drive, token.drive ? "account" : "Google Drive"), token.drive ? el("button", { textContent: "Refresh", data: { f: "again" }, onclick: () => Promise.all([loadVideos(), loadDrive()]).then(() => { paint(); say(`${count(videos.length)} found.`); }, (e) => say(e.message)) }) : ""], "Set it up, step by step", driveSteps(() => gid("cid2")), driveHelp()),
    account("fb", "Facebook and Instagram", "Where parents find the apps.", fb && { pic: fb.pic, text: `Connected to ${fb.name}` + (fb.ig ? ` and @${fb.ig.username}` : ". No Instagram account is linked to this Page yet.") }, choose ? [el("p", { textContent: "Which Page?" }), ...choose.map((p) => el("button", { textContent: p.name, onclick: () => { fb = p; choose = null; loadMeta().then(() => { paint(); say(`Connected to ${fb.name}.`); }, (e) => { say(e.message); paint(); }); } }))] : con("fb", fb, fb ? "Page" : "Facebook"), "First time? Do these steps", [
      step("Make the Page and the Instagram account", "Make a Facebook Page called Bizzing Hive. In Instagram, switch the account to Professional, then link it to the Page.", link("https://www.facebook.com/pages/create", "Create a Page"), link("https://www.facebook.com/settings/?tab=linked_instagram", "Link Instagram")),
      step("Make a free Meta app", "Create an app and choose the use case for managing a Page. Add the Instagram one too if it’s offered. Name it Bizzing Hive Studio.", link("https://developers.facebook.com/apps/creation/", "Create the app")),
      el("li", {}, el("h3", { textContent: "Tell it this page’s address" }), el("p", { textContent: "In the app, open Facebook Login, then Settings. Switch on Client OAuth login and Web OAuth login. Paste this under Valid OAuth Redirect URIs, then save." }), address(back)),
      step("Switch the app to Live", "Until it’s Live, only you can see what it posts. It asks for a privacy policy link first: use the one from your own app or site.", link("https://developers.facebook.com/apps/", "Open your apps")),
      el("li", {}, el("h3", { textContent: "Paste the App ID, then connect" }), idBox("aid", "Meta App ID", appId(), "It’s the long number at the top of the app’s page. Never paste the “app secret” here.", (t) => { if (/^[0-9a-f]{32}$/i.test(t)) { $("aid").value = ""; return say("That looks like the app secret. Don’t share it. Copy the App ID instead."); } keep.set("meta-app", t); })),
    ]),
    account("ig", "Instagram helper", "Instagram doesn’t let any tool set a date. This helper copies each video from your Facebook Page to Instagram, within the hour.", null, [], "How to switch it on", [
      step("Make a key for the helper", "In Meta business settings, open System users and add one. Give it your Page, your Instagram account and the Bizzing Hive Studio app. Press Generate token, choose Never expires, and tick instagram_basic, instagram_content_publish, pages_show_list and pages_read_engagement.", link("https://business.facebook.com/settings/system-users", "Open System users")),
      step("Give the key to GitHub", "Press New repository secret. Name it META_TOKEN and paste the key. GitHub hides it from everyone. Don’t paste it here or in a chat.", link("https://github.com/aayuvis/Bizzing-Videos/settings/secrets/actions/new", "Add the secret")),
      step("Try it", "Open the helper and press Run workflow. It says which video it copied, or that there was nothing to copy.", link("https://github.com/aayuvis/Bizzing-Videos/actions/workflows/instagram.yml", "Open the helper")),
      step("No helper? Use your phone", "Open this page on your phone and tap Share to Instagram on any video. The words are copied for you."),
    ]));
}

/* ---------- results ---------- */
const table = (head, rows) => el("div", { className: "scroll" }, el("table", {}, el("thead", {}, el("tr", {}, ...head.map((t) => el("th", { scope: "col", textContent: t })))), el("tbody", {}, ...rows.map((r) => el("tr", {}, ...r.map((c, i) => el(i ? "td" : "th", i ? { textContent: c } : { scope: "row", textContent: c })))))));
async function results() {
  $("tables").replaceChildren(); if (!channel && !fb) { $("rn").textContent = "Connect YouTube or Facebook first."; return; } $("rn").textContent = "Getting the numbers";
  try {
    const deep = {}; if (channel) { await loadTube(); try { const q = JSON.parse((await gcall("yt", "GET", "https://youtubeanalytics.googleapis.com/v2/reports?" + new URLSearchParams({ ids: "channel==MINE", startDate: "2026-12-01", endDate: ymd(new Date()), metrics: "views,averageViewPercentage,subscribersGained", dimensions: "video", sort: "-views", maxResults: "200" }))).responseText); for (const [id, , pct, subs] of q.rows ?? []) deep[id] = { pct, subs }; } catch { /* the plain view counts still show */ } } if (fb) await loadMeta();
    const rows = videos.map((v) => { const y = on(v, "yt")?.o, f = on(v, "fb")?.o, g = on(v, "ig")?.o; return { v, yt: y ? +(y.statistics?.viewCount ?? 0) : null, pct: deep[y?.id]?.pct, subs: deep[y?.id]?.subs ?? 0, fb: f ? +(f.views ?? 0) : null, ig: g ? (g.like_count ?? 0) + (g.comments_count ?? 0) : null }; }).filter((r) => r.yt !== null || r.fb !== null || r.ig !== null).sort((a, b) => b.yt + b.fb - a.yt - a.fb), n = (x) => (x === null || x === undefined ? "None yet" : x.toLocaleString());
    if (!rows.length) { $("rn").textContent = "Nothing is posted yet. Come back the day after the first video."; return; }
    const sum = (l, k) => l.reduce((s, r) => s + (r[k] ?? 0), 0); $("rn").textContent = `${count(rows.length)}. ${sum(rows, "yt").toLocaleString()} YouTube views, ${sum(rows, "fb").toLocaleString()} Facebook views, ${sum(rows, "ig").toLocaleString()} Instagram likes and comments, ${sum(rows, "subs").toLocaleString()} new subscribers.`;
    const by = Object.keys(P.subjects).map((k) => [k, rows.filter((r) => r.v.subject === k)]).filter(([, l]) => l.length).map(([k, l]) => [k, l, (sum(l, "yt") + sum(l, "fb")) / l.length]).sort((a, b) => b[2] - a[2]);
    $("tables").append(el("h2", { textContent: "By subject" }), table(["Subject", "Videos", "Views each"], by.map(([k, l, a]) => [subject(k).name, l.length, Math.round(a).toLocaleString()])), el("h2", { textContent: "By video" }), table(["Video", "YouTube views", "Watched", "Facebook views", "Instagram likes and comments"], rows.map((r) => [r.v.title, n(r.yt), r.pct == null ? "Not yet" : Math.round(r.pct) + "%", n(r.fb), n(r.ig)])), el("p", { className: "hint", textContent: "“Watched” is the share of the video people see on average. It runs two or three days behind." }));
  } catch (e) { $("rn").textContent = e.message; }
}

/* ---------- start ---------- */
function ready(x) {
  const { cut, ...m } = keep.json("edits")[x.id] ?? {}; if (cut ? cut !== x.sha256 : x.made >= "2026-12-28") for (const k of WORDS) delete m[k];     // before that day every tap kept all the words
  return { desc: "", caption: "", tags: [], kind: "short", kids: true, ai: true, pick: "plan", to: x.kind === "film" ? ["yt", "fb"] : ["yt", "fb", "ig"], ...x, ...m, card: x };
}
async function loadVideos() { const own = videos.filter((v) => v.own), was = new Map(videos.map((v) => [v.id, v])); videos = [...(await loadList()).map((x) => { const o = was.get(x.id); return { ...ready(x), ...(o && o.sha256 === x.sha256 ? { blob: o.blob, src: o.src, coverBlob: o.coverBlob, open: o.open } : {}) }; }), ...own]; }
function show(t) { tab = t; for (const s of ["plan", "videos", "styles", "results", "setup"]) $(s).hidden = s !== t; document.querySelectorAll("nav button").forEach((b) => b.setAttribute("aria-current", b.dataset.tab === t ? "page" : "false")); paint(); if (t === "results") results(); scrollTo(0, 0); }
document.querySelectorAll("nav button").forEach((b) => { b.onclick = () => { picked = b.dataset.tab; if (P) show(picked); }; });
$("time").value = keep.get("time") || "16:00"; $("time").onchange = () => { keep.set("time", $("time").value); paint(); }; $("from").onchange = paint;
$("ask").onclick = () => { const t = $("idea").value.trim(); if (!t) return say("Write what the video should be about."); copy(request($("isub").value, t, ""), "Copied. Paste it into the Bizzing Videos chat."); };
$("add").onclick = () => { const f = $("file").files[0], t = $("nt").value.trim(); if (!f || !t) return say("Choose a file and give it a title."); videos.push({ ...ready({ id: "own-" + Date.now(), title: t, desc: $("nd").value, subject: $("ns").value, ai: false }), own: true, blob: f, size: f.size, src: URL.createObjectURL(f) }); $("file").value = $("nt").value = $("nd").value = ""; paint(); say("Added to the list."); };
Promise.all([fetch("plan.json").then((r) => r.json()), fetch("styles.json").then((r) => r.json()).catch(() => null)]).then(([p, s]) => { P = p; looks = s; for (const id of ["isub", "ns"]) $(id).append(...Object.entries(p.subjects).map(([k, s]) => el("option", { value: k, textContent: s.name }))); show(picked || (clientId() || appId() ? "plan" : "setup")); aim(); return loadVideos().then(paint, (e) => say(e.message)); }).catch(() => say("The plan didn’t load. Reload the page."));
/** A link ending in #drive or #youtube opens those steps. */
function aim() { const k = { "#drive": "drive", "#youtube": "yt" }[location.hash]; if (k && P) steps(k); } addEventListener("hashchange", aim);
if (clientId()) gsi().catch(() => {});   // ready before the tap, so the browser lets Google's window open
