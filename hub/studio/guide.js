/* Google Drive, step by step. Words between *stars* are what Google's own pages say, so a person can find them.
   Checked against Google's help pages on 29 December 2026. {gmail} and the project number are filled in by the page. */
"use strict";
/** The switch only counts in the project the Client ID was made in. The number at the front of the Client ID is that project's number. */
const WHICH = (n) => "Pick the one your Client ID was made in. That’s usually the project you made for Uprooters Studio. " + (n ? `Its number is ${n}. This page’s button already asks for that project, so if Google still asks, you’re probably in the wrong Google account: check the round picture in the top right corner first. ` : "") + "Not sure? Pick one, then open Google clients in step 6. If the Client ID you use here is in that list, it’s the right project. If it isn’t, try the next one. A project with Gemini in its name is usually the one for the voices. No projects at all? Do step 2 first.";
const STEPS = () => { const n = project(), yours = "the project you made for Uprooters Studio"; return [
  { id: "account", title: "Open Google Cloud with your own Gmail", links: [["", "Open Google Cloud"]],
    why: "Google Cloud is where Google keeps the switches for tools like this one. It’s free here, and you don’t need a card.",
    how: ["Do this on a computer if you can. Google’s pages are fiddly on a phone.", "Press the button below. It opens in a new tab, so this page stays here.", "Look at the round picture in the top right corner. It has to be your own Gmail. If it’s a work account, press the picture and pick your Gmail.", "First time there? Pick your country, tick the box for the terms, and press *Agree and continue*.", "If a banner offers a free trial or credits, ignore it."] },
  { id: "project", title: "Pick the project", links: [[n ? "home/dashboard" : "projectcreate", n ? "Open your project" : "Make a new project"]],
    why: "A project is a folder that holds the switches. Everything below has to happen in the same one.",
    how: n ? [`You already have one. Its number is ${n}, and it comes from the Client ID saved on this page.`, "Every button in these steps opens that project for you, so don’t make a new one.", "If Google says you don’t have access to it, you’re in the wrong Google account. Go back to step 1."]
      : [`Press the project name at the top of Google’s page, next to *Google Cloud*. It may say *Select a project*.`, `If you see ${yours}, pick it and go to step 3.`, "If you don’t, press the button below. Type Bizzing Hive Studio as the *Project name*, leave the rest alone, and press *Create*.", "Wait until Google says the project is ready. Then press the project name at the top again and pick it."] },
  { id: "api", title: "Switch on the Google Drive API", links: [["apis/library/drive.googleapis.com", "Open the Google Drive API page"]],
    why: "This is the switch that lets a tool put files in Drive. While it’s off, nothing can be saved.",
    how: ["Press the button below. The page should say *Google Drive API* in big letters.", n ? "" : "Check the project name at the top is the one from step 2.", "Press the blue *Enable* button, and wait for the page to change.", "It’s on when the blue button says *Manage* instead.", "Google can take up to five minutes to notice. You can carry on with the next step."].filter(Boolean),
    stuck: [["It asks which project", WHICH(n)], ["It says Manage, not Enable", "It’s already on. Go to the next step."], ["It says I need more access, or that I don’t have permission", "You’re in the wrong Google account. Press the round picture in the top right corner, pick your own Gmail, then open the page again from here."], ["It asks for a card or for billing", "The Drive API doesn’t need one. You’re on a different page: close it and use the button here."]] },
  { id: "app", title: "Tell Google what this tool is called", links: [["auth/overview", "Open Google Auth Platform"]],
    why: "Google shows this name when you sign in.",
    how: ["Press the button below. If you see a menu with *Branding*, *Audience* and *Clients* and no *Get started* button, it’s already done. Go to the next step.", "If it says the platform isn’t configured yet, press *Get started*.", "*App name*: type Bizzing Hive Studio. *User support email*: pick your Gmail. Press *Next*.", "*Audience*: pick *External*. Press *Next*.", "*Contact Information*: type your Gmail. Press *Next*.", "Tick the box to agree to Google’s user data policy. Press *Continue*, then *Create*.", "Don’t add a logo. Google may then want to review the tool first."] },
  { id: "guest", title: "Put your Gmail on the guest list", links: [["auth/audience", "Open Audience"]],
    why: "Until a tool is published, Google lets in only the addresses on its list. That includes you.",
    how: ["Press the button below. *Publishing status* should say *Testing*. Leave it like that.", "If *User type* says *Internal*, press *Make external* first.", "Find *Test users* and press *Add users*.", "Type the Gmail address whose Drive should hold the videos, then press *Save*.", "Check the address is now in the list. If it was there already, you’re done."],
    stuck: [["I can’t find Test users", "If Publishing status says In production, there’s no guest list and you don’t need one. Go to the next step."], ["It keeps asking me to allow it again", "That’s normal. While a tool is in Testing, Google forgets your yes after seven days. Connect again and nothing is lost."]] },
  { id: "id", title: "Get the Client ID and paste it here", links: [["auth/clients", "Open Google clients"]], box: true,
    why: "It’s the tool’s name tag. It isn’t a password.",
    how: ["Press the button below. If there’s a client in the list already, press its name and go to the *Authorized JavaScript origins* line.", "If the list is empty, press *Create client*. *Application type*: pick *Web application*. *Name*: type Bizzing Hive Studio.", "Find *Authorized JavaScript origins*, press *Add URI*, and paste the address you see here. No slash at the end. Leave *Authorized redirect URIs* empty.", "Press *Create*, or *Save* if the client was there already.", "Copy the *Client ID* and paste it in the box here. It ends in .apps.googleusercontent.com.", "Google may show a client secret as well. Don’t copy that one, and don’t send it to anyone.", "A new address usually works after five minutes. Google says it can take a few hours."] },
  { id: "connect", title: "Connect your Drive", connect: true,
    why: "Google asks you once. After that it’s one tap each time you open this page.",
    how: ["Press *Connect now*. Google opens a small window.", "Pick your own Gmail. Not a work account, and not the Bizzing Hive channel: a channel has no Drive.", "If it says *Google hasn’t verified this app*, press *Continue*. It’s your own app.", "Google asks if the tool may work with the Drive files it makes. Tick the box if there is one, then press *Continue*.", "Back here, the page shows the address and asks if it’s right. Press *Yes, save here*.", "If the Drive API is still off, a box opens and tells you. Leave it open: it keeps checking and carries on by itself."] },
  { id: "save", title: "Save the videos", save: true,
    why: "Each video becomes one normal file.",
    how: ["Press the button below. It saves the videos one after another.", "Use Wi-Fi, and keep this page open until it says Done. On a phone, keep the screen on too.", "Then open Google Drive. The videos are in *My Drive*, in a folder called *Bizzing Hive*.", "If it stops halfway, press Save again. It skips what’s already there."] },
]; };
const ticks = () => keep.json("drive-steps"); let openStep = null;
/** Some steps the page can see for itself; the rest are ticked by hand and remembered on this device. */
function finished(id) {
  if (id === "save") return !!token.drive && videos.length > 0 && !unsaved().length; if (keep.get("drive-home")) return true; if (id === "connect") return false;
  if (["project", "app", "id"].includes(id) && goodId(clientId())) return true; if (channel && id !== "api") return true; return id !== "id" && !!ticks()[id];
}
const marked = (t) => t.split("*").map((x, i) => (i % 2 ? el("b", { textContent: x }) : x));
const size = (b) => (b >= 1e9 ? (b / 1e9).toFixed(1) + " GB" : Math.max(1, Math.round(b / 1e6)) + " MB"), total = (l) => l.reduce((n, v) => n + (v.size ?? 0), 0);
function driveSteps(gid) {
  const all = STEPS(), first = all.find((s) => !finished(s.id))?.id, now = openStep ?? first;
  return all.map((s, i) => {
    const done = finished(s.id), next = all[i + 1], u = unsaved(), go_ = s.links?.map(([path, t]) => link(cloud(path), t, done || s.id !== now ? "b" : "b go")) ?? [];
    if (s.connect) go_.push(el("button", { className: "go", textContent: token.drive ? "Connected" : "Connect now", disabled: !!token.drive, data: { f: "step-connect" }, onclick: () => go("drive", true) }));
    if (s.save) go_.push(token.drive && u.length ? el("button", { className: "go", textContent: `Save ${count(u.length)}, ${size(total(u))}`, data: { f: "step-save" }, onclick: () => { show("videos"); saveAll(); } }) : "", link("https://drive.google.com/drive/my-drive", "Open Google Drive"));
    const det = el("details", { open: s.id === now }, el("summary", { textContent: s.title, data: { f: "step-" + s.id }, onclick: () => { openStep = det.open ? "" : s.id; for (const d of document.querySelectorAll("#steps-drive li>details")) if (d !== det) d.open = false; } }),
      el("p", { textContent: s.why }), el("ul", { className: "how" }, ...s.how.map((t) => el("li", {}, ...marked(t)))), s.box ? el("div", {}, address(location.origin), gid()) : "",
      el("div", { className: "row" }, ...go_, !done && next && !s.connect && !s.box ? el("button", { textContent: "Done, next step", data: { f: "tick-" + s.id }, onclick: () => { keep.put("drive-steps", { ...ticks(), [s.id]: true }); openStep = null; paint(); $("step-" + (all.find((x) => !finished(x.id))?.id ?? s.id))?.scrollIntoView({ block: "start" }); } }) : ""),
      ...(s.stuck ?? []).map(([q, a]) => el("details", { className: "stuck" }, el("summary", { textContent: q }), el("p", { textContent: a }))));
    return el("li", { id: "step-" + s.id, className: done ? "done" : "" }, det);
  });
}
/** Below the steps: what to do when Google says no, and the way round Google altogether. */
const driveHelp = () => el("div", { className: "help" }, el("h3", { textContent: "Not working?" }), el("p", { textContent: "Find the message Google showed you and see its fix. Or put a video in Drive by hand: open Videos, press Watch, then Save to this device. In Google Drive press New, then File upload, and pick the file." }),
  el("div", { className: "row" }, el("button", { textContent: "Google showed an error", data: { f: "err-drive" }, onclick: () => whyNot("drive") }), el("button", { textContent: "Copy a report for Claude", data: { f: "report" }, onclick: () => copy(report(), "Copied. Paste it into the Bizzing Videos chat.") })));
/** Says where things stand, with no address, Client ID or sign-in in it. */
const report = () => ["Google Drive isn’t working in the Studio.", `Client ID on this device: ${goodId(clientId()) ? "yes" : "no"}.`, `YouTube connected: ${channel ? "yes" : "no"}.`, `Drive connected: ${token.drive ? "yes" : asked ? "waiting for my yes" : "no"}.`, `Drive confirmed on this device before: ${keep.get("drive-home") ? "yes" : "no"}.`, `Steps finished: ${STEPS().map((s, i) => (finished(s.id) ? i + 1 : 0)).filter(Boolean).join(", ") || "none"}.`, `Videos still to save: ${unsaved().length}.`, `Last problem: ${lastProblem.replace(/\S+@\S+\w/g, "(address)") || "none on this visit"}`].join("\n");
