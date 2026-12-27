/* Facebook sends its answer here. It is passed to the open page on this same site, then wiped from the address bar. */
"use strict";
const answer = Object.fromEntries(new URLSearchParams(location.hash.slice(1) || location.search.slice(1)));
history.replaceState(null, "", location.pathname);
const line = new BroadcastChannel("bizzing-hub-meta"); line.postMessage(answer); line.close();
setTimeout(() => window.close(), 300);
