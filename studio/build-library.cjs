#!/usr/bin/env node
/* ============================================================================
   STUDIO LIBRARY — build step
   ----------------------------------------------------------------------------
   Turns the asset scanner's manifest (Bizzing-Bee: tools/asset-library/scan.cjs,
   which EXECUTES the art modules and harvests what they draw, because most of the
   art is not in a file) into what the studio console loads:

     studio/lib/index.json          counts per app · folders · 6 sample thumbs each ·
                                    voice-clip counts · each app's palette and type ·
                                    Bizzing India's story list · the video cast
     studio/lib/<repo>.json         one row per picture, with its thumbnail

   NOTHING HERE IS COMMITTED. studio/lib/ is build output derived from the apps'
   own art and is gitignored, for the same reason films/ never holds a copy of the
   app's narration: a copy is a fork, and a fork drifts. Rebuild it when the art
   changes.

   USAGE
     node studio/build-library.cjs --manifest <scan build>/manifest.json \
                                   --apps <dir holding the app checkouts> \
                                   [--out studio/lib]
   ==========================================================================*/
'use strict';
const fs = require('fs');
const path = require('path');

const argv = process.argv.slice(2);
const arg = (k, d) => { const i = argv.indexOf(k); return i >= 0 && argv[i + 1] ? argv[i + 1] : d; };
const MANIFEST = arg('--manifest');
const APPS = arg('--apps');
const OUT = arg('--out', path.join(__dirname, 'lib'));
if (!MANIFEST || !APPS) {
  console.error('usage: build-library.cjs --manifest <manifest.json> --apps <dir with the app checkouts> [--out studio/lib]');
  process.exit(2);
}

const LABEL = {
  'bizzingindia.com': 'Bizzing India',
  'Bizzing-Bee': 'Bizzing Bee',
  'bizzingfinance': 'Bizzing Finance',
  'bizzing-bee-books': 'Bee Books',
  'Bizzing-Videos': 'Video cast & plates',
};
const ORDER = Object.keys(LABEL);

/* the folder a picture lives in, with the app's own prefix dropped so the filter
   reads "art / story" rather than "app / art / story" */
function folderOf(rel) {
  let d = path.dirname(rel).replace(/\\/g, '/');
  d = d.replace(/^(app|spellbound-app|public)\//, '');
  return d === '.' ? '(root)' : d;
}

const man = JSON.parse(fs.readFileSync(MANIFEST, 'utf8'));
fs.mkdirSync(OUT, { recursive: true });

const byRepo = {};
for (const a of man) {
  if (!LABEL[a.repo]) continue;
  /* hand-offs, docs and tooling hold screenshots and reference images, not art */
  if (/^(project|docs|tools|\.github)\//.test(a.rel)) continue;
  /* masters/ holds the full-size originals of art/ — the same pictures, once more */
  if (/(^|\/)masters\//.test(a.rel)) continue;
  (byRepo[a.repo] = byRepo[a.repo] || []).push({
    /* id: a file is its path; a code-drawn thing shares its source file with its
       siblings, so it is the path plus the name it was harvested under */
    id: a.kind === 'raster' || a.kind === 'svg' ? a.rel : a.rel + '#' + (a.name || '').replace(/^esm_/, ''),
    p: a.rel, n: (a.name || '').replace(/^esm_/, ''), k: a.kind, t: a.thumb || '', w: a.w || 0, h: a.h || 0,
    W: a.wrapped ? 1 : 0, b: a.bytes || 0, f: folderOf(a.rel),
  });
}

const repos = [];
for (const id of ORDER) {
  const rows = byRepo[id]; if (!rows) continue;
  /* The picker opens on what a person is hunting for: finished paintings, in the
     folders that hold them, before vectors, before code-drawn fragments. (The dev
     library sorts the other way round — there the fragments ARE the finding.) */
  const rank = { raster: 0, svg: 1, computed: 2 };
  const folderRank = f => /story|epic|world|cover|plate|book|bhugol|sabhyata|itihaas|state|banner|cast/.test(f) ? 0 : 1;
  rows.sort((x, y) => rank[x.k] - rank[y.k] || folderRank(x.f) - folderRank(y.f) || x.f.localeCompare(y.f) || (x.n || x.p).localeCompare(y.n || y.p));
  const folders = {};
  rows.forEach(r => { folders[r.f] = (folders[r.f] || 0) + 1; });
  const kinds = { raster: 0, svg: 0, computed: 0 };
  rows.forEach(r => { kinds[r.k]++; });
  /* samples: the most recognisable things — story paintings, then anything named */
  const pref = rows.filter(r => r.t && /story|cover|world|plate|hero|cast|book/.test(r.f + ' ' + r.n));
  const pool = (pref.length >= 6 ? pref : rows.filter(r => r.t));
  const samples = [];
  for (let i = 0; i < pool.length && samples.length < 6; i += Math.max(1, Math.floor(pool.length / 6))) samples.push({ p: pool[i].p, t: pool[i].t });
  fs.writeFileSync(path.join(OUT, id + '.json'), JSON.stringify(rows));
  repos.push({ id, label: LABEL[id], n: rows.length, kinds,
    folders: Object.entries(folders).sort((a, b) => b[1] - a[1]).map(([f, n]) => ({ f, n })), samples });
  console.log(`${id.padEnd(20)} ${String(rows.length).padStart(5)} pictures  (${kinds.raster} raster · ${kinds.svg} svg · ${kinds.computed} code-drawn)`);
}

/* ---- voice: counts only. 144,000 clips are not a browsing surface; the daemon
   resolves a story or a word to its clips by id. ---- */
function countMp3(dir) { let n = 0; try { for (const e of fs.readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, e.name); if (e.isDirectory()) n += countMp3(p); else if (/\.mp3$/i.test(e.name)) n++; } } catch (e) {} return n; }
const voice = {};
const VOICE_DIRS = { 'bizzingindia.com': 'app/voice', 'Bizzing-Bee': 'spellbound-app/voice', 'bizzingfinance': 'app/public/voice' };
for (const [id, rel] of Object.entries(VOICE_DIRS)) {
  const dir = path.join(APPS, id, rel); if (!fs.existsSync(dir)) continue;
  const subs = fs.readdirSync(dir, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => ({ f: e.name, n: countMp3(path.join(dir, e.name)) })).filter(x => x.n).sort((a, b) => b.n - a.n);
  voice[id] = { at: rel, total: subs.reduce((a, x) => a + x.n, 0) || countMp3(dir), folders: subs };
}

/* ---- look: each app's palette and type, read from its own tokens file ---- */
const TOKENS = { 'bizzingindia.com': 'app/tokens.css', 'Bizzing-Bee': 'spellbound-app/tokens.css', 'bizzingfinance': 'app/styles/tokens.css' };
const WANT = ['accent', 'action', 'lit', 'treasure', 'good', 'grow', 'bad', 'spend', 'save', 'give', 'ground', 'paper', 'text', 'ink', 'muted', 'mist', 'tint'];
const look = {};
for (const [id, rel] of Object.entries(TOKENS)) {
  const p = path.join(APPS, id, rel); if (!fs.existsSync(p)) continue;
  const css = fs.readFileSync(p, 'utf8');
  const colors = [];
  for (const w of WANT) { const m = css.match(new RegExp('--' + w + '\\s*:\\s*(#[0-9a-fA-F]{6})')); if (m) colors.push({ name: w, hex: m[1] }); }
  const font = n => { const m = css.match(new RegExp('--' + n + '\\s*:\\s*["\']([^"\',]+)')); return m ? m[1] : ''; };
  look[id] = { at: rel, colors, display: font('display'), body: font('body') || font('ui'), mono: font('mono') };
}

/* ---- stories: Bizzing India's catalogue, id + title + badge ---- */
let stories = [];
const indiaApp = path.join(APPS, 'bizzingindia.com', 'app');
if (fs.existsSync(indiaApp)) {
  for (const f of fs.readdirSync(indiaApp).filter(x => /^data-stories.*\.js$/.test(x))) {
    const s = fs.readFileSync(path.join(indiaApp, f), 'utf8');
    const re = /id\s*:\s*['"]([a-z0-9.\-_]+)['"][^{}]*?title\s*:\s*['"]([^'"]+)['"](?:[^{}]*?badge\s*:\s*['"]([a-z]+)['"])?/g; let m;
    while ((m = re.exec(s))) stories.push({ id: m[1], title: m[2], badge: m[3] || '' });
  }
}

/* ---- cast: the shared video cast, one row per character ---- */
const cast = [];
const castDir = path.join(APPS, 'Bizzing-Videos', 'cast');
if (fs.existsSync(castDir)) for (const e of fs.readdirSync(castDir, { withFileTypes: true })) {
  if (!e.isDirectory()) continue;
  const cells = fs.readdirSync(path.join(castDir, e.name)).filter(x => /\.png$/i.test(x));
  const row = (byRepo['Bizzing-Videos'] || []).find(r => r.p === 'cast/' + e.name + '/' + cells[0]);
  cast.push({ id: e.name, cells: cells.length, t: row ? row.t : '' });
}

const index = { built: new Date().toISOString(), repos, voice, look, stories, cast };
fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(index));
console.log(`\nindex.json: ${repos.reduce((a, r) => a + r.n, 0)} pictures · ${Object.values(voice).reduce((a, v) => a + v.total, 0)} voice clips · ${stories.length} stories · ${cast.length} cast`);
console.log(`→ ${OUT}`);
