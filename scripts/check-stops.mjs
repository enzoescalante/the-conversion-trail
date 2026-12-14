// Two checks, run by `npm run check` (on GitHub before every walk, so before every publish).
//
// 1. The code still builds the trail the same way.
//    tests/fixtures/content is a frozen copy of the content files. It is built with today's code
//    (the loader in trail-content.js and the page's own data code in index.html) and must come out
//    exactly like the saved snapshots in tests/fixtures/*-original.json: STOPS, the puddle questions
//    (TRAPS) and the "what to ask" lists (ASK). A code change that alters what the page builds fails
//    here. Text saved in the /admin editor never touches the frozen copy, so it cannot fail here.
//
// 2. The live content in content/ is sound.
//    Editors change the words, so the words are not compared with anything. What is checked is what
//    would break the trail: content that cannot be built, a missing stop, an empty field or list,
//    a placeholder or source tag the trail cannot fill, and a formatting tag left open.
//
// Usage: npm run check
//        npm run check -- --write                      after a code change that is meant to change what
//                                                      the page builds: copies content/ into the frozen
//                                                      copy and re-takes the snapshots
//        npm run check -- --from-html <file> --write   the same, with the data code of another page
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTrailContent } from '../trail-content.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const frozenRoot = path.join(root, 'tests', 'fixtures');
const fx = (name) => path.join(frozenRoot, `${name}-original.json`);
const args = process.argv.slice(2);
const fromHtml = args.includes('--from-html') ? args[args.indexOf('--from-html') + 1] : path.join(root, 'index.html');

// Same data, keys in any order.
const canon = (x) => (Array.isArray(x) ? x.map(canon)
  : x && typeof x === 'object' ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, canon(x[k])])) : x);
const same = (a, b) => JSON.stringify(canon(a)) === JSON.stringify(canon(b));

// Builds the trail's data from the content under contentRoot, the way the page does.
function build(contentRoot) {
  const content = loadTrailContent(contentRoot);
  const html = fs.readFileSync(fromHtml, 'utf8');
  const start = html.indexOf("var V='<span");
  const end = html.indexOf('var TOTAL_RELICS=');
  if (start < 0 || end < 0) throw new Error('Could not find the trail data code in ' + fromHtml);
  const ctx = { window: { TRAIL_CONTENT: JSON.parse(JSON.stringify(content)) }, IC: (n) => `[icon:${n}]` };
  vm.createContext(ctx);
  // Run the data definitions only, stopping before code that needs a browser.
  vm.runInContext(html.slice(start, end) + '\nthis.__D={stops:STOPS,traps:TRAPS,ask:ASK};', ctx);
  return { content, page: JSON.parse(JSON.stringify(ctx.__D)) };
}

if (args.includes('--write')) {
  const to = path.join(frozenRoot, 'content');
  fs.rmSync(to, { recursive: true, force: true });
  fs.mkdirSync(to, { recursive: true });
  fs.copyFileSync(path.join(root, 'content', 'clinic.json'), path.join(to, 'clinic.json'));
  for (const dir of ['stops', 'puddles']) fs.cpSync(path.join(root, 'content', dir), path.join(to, dir), { recursive: true });
  const { page } = build(frozenRoot);
  for (const k of ['stops', 'traps', 'ask']) fs.writeFileSync(fx(k), JSON.stringify(page[k], null, 1) + '\n');
  console.log(`Froze a copy of content/ and wrote snapshots: ${page.stops.length} stops, ${Object.keys(page.traps).length} puddles, ${Object.keys(page.ask).length} ask lists.`);
  process.exit(0);
}

let bad = 0;
const fail = (line) => { bad++; console.log(line); };

// ---- 1. the code, against the frozen copy ----
const frozen = build(frozenRoot);
const snap = JSON.parse(fs.readFileSync(fx('stops'), 'utf8'));
snap.forEach((s, i) => { if (!same(s, frozen.page.stops[i])) fail(`Code check: stop ${i + 1} of the frozen copy is no longer built the way it was.`); });
if (frozen.page.stops.length !== snap.length) fail(`Code check: expected ${snap.length} stops from the frozen copy, got ${frozen.page.stops.length}.`);
for (const k of ['traps', 'ask']) {
  const want = JSON.parse(fs.readFileSync(fx(k), 'utf8'));
  for (const n of new Set([...Object.keys(want), ...Object.keys(frozen.page[k])])) {
    if (!same(want[n], frozen.page[k][n])) fail(`Code check: the ${k === 'traps' ? 'puddle' : 'ask list'} for stop ${n} of the frozen copy is no longer built the way it was.`);
  }
}
if (bad) console.log('If the code change was meant to do this, run: npm run check -- --write');

// ---- 2. the live content ----
// The small source tags the page knows ({{badge:...}}); see STOPS in index.html.
const BADGES = ['verified', 'clinic', 'inferred'];
const VOID_TAGS = ['br', 'hr', 'img', 'wbr'];

// Same fields filled in as in the frozen copy: nothing the page needs is empty or missing.
function filled(want, got, where) {
  if (typeof want === 'string') {
    if (typeof got !== 'string' || !got.trim()) fail(`${where} is empty.`);
  } else if (Array.isArray(want)) {
    if (!Array.isArray(got) || !got.length) fail(`${where} has nothing in it.`);
    else got.forEach((g, i) => filled(want[0], g, `${where}, item ${i + 1}`));
  } else if (want && typeof want === 'object') {
    if (!got || typeof got !== 'object' || Array.isArray(got)) fail(`${where} is missing.`);
    else for (const k of Object.keys(want)) filled(want[k], got[k], `${where}, "${k}"`);
  }
}

// Every piece of text: placeholders the trail can fill, and formatting tags that close.
function words(x, where) {
  if (Array.isArray(x)) x.forEach((v, i) => words(v, `${where}, item ${i + 1}`));
  else if (x && typeof x === 'object') for (const k of Object.keys(x)) words(x[k], `${where}, "${k}"`);
  if (typeof x !== 'string') return;
  for (const m of x.matchAll(/\{\{badge:(\w+)\}\}/g)) {
    if (!BADGES.includes(m[1])) fail(`${where} uses the source tag ${m[0]}, which does not exist. Use ${BADGES.map((b) => `{{badge:${b}}}`).join(', ')}.`);
  }
  const rest = x.replace(/\{\{badge:\w+\}\}/g, '');
  if (rest.includes('{{') || rest.includes('}}')) fail(`${where} has a {{placeholder}} the trail cannot fill. Check its spelling and that it has no spaces.`);
  const open = {};
  for (const m of x.matchAll(/<(\/?)([a-zA-Z][a-zA-Z0-9]*)\b[^<>]*>/g)) {
    const tag = m[2].toLowerCase();
    if (VOID_TAGS.includes(tag) || m[0].endsWith('/>')) continue;
    open[tag] = (open[tag] || 0) + (m[1] ? -1 : 1);
  }
  for (const tag of Object.keys(open)) {
    if (open[tag] !== 0) fail(`${where} has a <${tag}> formatting tag that is not opened and closed the same number of times.`);
  }
}

let live = null;
try {
  live = build(root);
} catch (e) {
  fail(`Content check: the content cannot be built. ${e.message}`);
}
if (live) {
  const want = frozen.content;
  const got = live.content;
  if (got.stops.length !== want.stops.length) fail(`Content check: the trail needs ${want.stops.length} stops, found ${got.stops.length}.`);
  want.stops.forEach((s, i) => {
    const n = i + 1;
    if (!got.stops[i]) return;
    filled(s, got.stops[i], `Content check: stop ${n}`);
    filled(want.ask[n], got.ask[n], `Content check: stop ${n}, "ask"`);
    filled(want.traps[n], got.traps[n], `Content check: the puddle for stop ${n}`);
    words(got.stops[i], `Content check: stop ${n}`);
    words(got.ask[n], `Content check: stop ${n}, "ask"`);
    words(got.traps[n], `Content check: the puddle for stop ${n}`);
  });
}

if (bad) process.exit(1);

const edited = [];
live.page.stops.forEach((s, i) => {
  const n = i + 1;
  if (!same(s, frozen.page.stops[i]) || !same(live.page.ask[n], frozen.page.ask[n]) || !same(live.page.traps[n], frozen.page.traps[n])) edited.push(n);
});
console.log(`Code check passed: the frozen copy is built exactly as before (${snap.length} stops, puddles and ask lists).`);
console.log(`Content check passed: all ${live.page.stops.length} stops, puddles and ask lists are sound.`);
console.log(edited.length
  ? `Text differs from the frozen copy at stop ${edited.join(', ')}. That is expected after edits in the editor.`
  : 'The live text is the same as the frozen copy.');
