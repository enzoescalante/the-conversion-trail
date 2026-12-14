// Reads the trail's content files at build time and puts them into the page as
// window.TRAIL_CONTENT, before the page's own scripts run.
//
//   content/clinic.json        clinic settings (names, case system, approver)
//   content/stops/*.json       one file per stop, including its "what to ask" list
//   content/puddles/*.ink      one puddle question per stop, written in Ink
//
// Clinic placeholders such as {{caseSystem}} are filled here. Badge placeholders
// ({{badge:verified}} and the like) and the email cards are built by the page.
// The files are shaped for the /admin editor (lists of objects); this loader
// turns them back into the shapes the page has always used.
import fs from 'node:fs';
import path from 'node:path';
import { Compiler } from 'inkjs/full';

const STOP_KEYS = ['n', 'label', 'title', 'when', 'lede', 'client', 'tool', 'clinic', 'matter',
  'commsLead', 'comms', 'pack', 'hazard', 'auth'];
const COMMS_KEYS = ['to', 'cc', 'subject', 'body'];
const WHO = { client: 'c', attorney: 'a', partner: 'p', yourself: 's' };
// Tokens the page fills in at run time. Puddle scripts write them as {SIGN}.
const PAGE_TOKENS = ['SIGN', 'EFF'];

function pick(obj, keys, where) {
  const extra = Object.keys(obj).filter((k) => !keys.includes(k));
  if (extra.length) throw new Error(`${where}: unexpected field ${extra.join(', ')}`);
  const out = {};
  for (const k of keys) if (obj[k] !== undefined && obj[k] !== null && obj[k] !== '') out[k] = obj[k];
  return out;
}

// Ink reads "* {x} text" as a condition and "[...]" in an answer as hidden text.
// Clinicians type answers as plain sentences, so make both mean what they look like.
function inkFriendly(src) {
  return src.split('\n').map((line) => {
    const m = line.match(/^(\s*[*+]\s+)(.*)$/);
    if (!m) return line;
    let text = m[2].replace(/(^|[^\\])([[\]])/g, '$1\\$2');
    if (text.startsWith('{')) text = '<>' + text;
    return m[1] + text;
  }).join('\n');
}

function splitFrontmatter(raw, where) {
  const m = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!m) throw new Error(`${where}: missing the --- settings block at the top`);
  const meta = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^(\w+):\s*(.*)$/);
    if (!kv) continue;
    let v = kv[2].trim();
    if (/^".*"$/.test(v)) v = JSON.parse(v);
    else if (/^'.*'$/.test(v)) v = v.slice(1, -1).replace(/''/g, "'");
    else if (/^\d+$/.test(v)) v = Number(v);
    meta[kv[1]] = v;
  }
  return { meta, body: m[2] };
}

export function compilePuddle(raw, clinic, where) {
  const { meta, body } = splitFrontmatter(raw, where);
  const vars = [
    ...PAGE_TOKENS.map((t) => `VAR ${t} = "\\{${t}\\}"`),
    ...Object.entries(clinic).filter(([, v]) => typeof v === 'string')
      .map(([k, v]) => `VAR ${k} = ${JSON.stringify(v).replace(/[{}[\]]/g, '\\$&')}`),
  ];
  let script = inkFriendly(body.trim());
  if (!/->/.test(script)) script += '\n- -> END';
  const compiler = new Compiler(vars.join('\n') + '\n' + script + '\n');
  let story;
  try { story = compiler.Compile(); } catch (e) {
    throw new Error(`${where}: Ink could not read this puddle. ${(compiler.errors || []).join(' ') || e.message}`);
  }
  if (compiler.errors && compiler.errors.length) throw new Error(`${where}: ${compiler.errors.join(' ')}`);
  let q = '';
  while (story.canContinue) q += story.Continue();
  const choices = story.currentChoices;
  if (choices.length < 2) throw new Error(`${where}: a puddle needs at least two answers, each starting with *`);
  const right = choices.map((c, i) => ((c.tags || []).includes('correct') ? i : -1)).filter((i) => i >= 0);
  if (right.length !== 1) throw new Error(`${where}: mark exactly one answer with #correct (found ${right.length})`);
  return { stop: meta.stop, trap: { q: q.trim(), o: choices.map((c) => c.text.trim()), a: right[0] } };
}

export function loadTrailContent(root) {
  const dir = path.join(root, 'content');
  const clinic = JSON.parse(fs.readFileSync(path.join(dir, 'clinic.json'), 'utf8'));
  const fill = (x) => {
    if (typeof x === 'string') {
      return x.replace(/\{\{(\w+)\}\}/g, (m, k) => {
        if (!(k in clinic)) throw new Error(`Unknown placeholder ${m} in content`);
        return clinic[k];
      });
    }
    if (Array.isArray(x)) return x.map(fill);
    if (x && typeof x === 'object') return Object.fromEntries(Object.entries(x).map(([k, v]) => [k, fill(v)]));
    return x;
  };

  const files = fs.readdirSync(path.join(dir, 'stops')).filter((f) => f.endsWith('.json')).sort();
  const ask = {};
  const stops = files.map((f, i) => {
    const where = `content/stops/${f}`;
    const raw = fill(JSON.parse(fs.readFileSync(path.join(dir, 'stops', f), 'utf8')));
    if (raw.n !== i + 1) throw new Error(`${where} has n=${raw.n}, expected ${i + 1}`);
    ask[raw.n] = (raw.ask || []).map((x) => {
      if (!WHO[x.who]) throw new Error(`${where}: "who" must be one of ${Object.keys(WHO).join(', ')}`);
      return [WHO[x.who], x.question];
    });
    delete raw.ask;
    if (Array.isArray(raw.pack)) {
      raw.pack = raw.pack.map((p) => (Array.isArray(p) ? p : [p.document, p.status]));
    }
    const s = pick(raw, STOP_KEYS, where);
    if (s.comms) s.comms = pick(s.comms, COMMS_KEYS, `${where} comms`);
    return s;
  });

  const traps = {};
  const pdir = path.join(dir, 'puddles');
  for (const f of fs.readdirSync(pdir).filter((x) => x.endsWith('.ink')).sort()) {
    const { stop, trap } = compilePuddle(fs.readFileSync(path.join(pdir, f), 'utf8'), clinic, `content/puddles/${f}`);
    if (!(stop >= 1 && stop <= stops.length)) throw new Error(`content/puddles/${f}: stop must be 1 to ${stops.length}`);
    if (traps[stop]) throw new Error(`content/puddles/${f}: stop ${stop} already has a puddle`);
    traps[stop] = trap;
  }
  stops.forEach((s) => { if (!traps[s.n]) throw new Error(`Stop ${s.n} has no puddle in content/puddles`); });

  return { clinic, stops, ask, traps };
}

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export function readSite(root) {
  const file = path.join(root, 'content', 'site.json');
  if (!fs.existsSync(file)) return {};
  const site = JSON.parse(fs.readFileSync(file, 'utf8'));
  const id = String(site.umamiWebsiteId || '').trim();
  if (id && !UUID.test(id)) throw new Error('content/site.json: the Umami website ID should look like 1a2b3c4d-1234-5678-9abc-1a2b3c4d5e6f');
  return { ...site, umamiWebsiteId: id };
}

export default function trailContent() {
  let root = process.cwd();
  return {
    name: 'trail-content',
    configResolved(cfg) { root = cfg.root; },
    configureServer(server) {
      server.watcher.add(path.join(root, 'content'));
      const reload = (f) => {
        if (f.includes(`${path.sep}content${path.sep}`)) server.ws.send({ type: 'full-reload' });
      };
      server.watcher.on('change', reload);
      server.watcher.on('add', reload);
    },
    transformIndexHtml(html, ctx) {
      // Only the trail page gets the content; the /admin page does not need it.
      const file = (ctx && (ctx.filename || ctx.path)) || '';
      if (file.includes(`${path.sep}admin${path.sep}`) || file.includes('/admin/')) return html;
      const json = JSON.stringify(loadTrailContent(root)).replace(/</g, '\\u003c');
      const tags = [{ tag: 'script', children: `window.TRAIL_CONTENT=${json};`, injectTo: 'head' }];
      // Usage counts (Phase 5): only on the published site, and only once an Umami website ID is set
      // in content/site.json ("Site settings" in /admin). Umami counts visits and the trail's events
      // (walk started, stop cleared, puddle missed, trail finished), with no names, answers or cookies.
      const id = readSite(root).umamiWebsiteId;
      if (!(ctx && ctx.server) && id) {
        tags.push({ tag: 'script', attrs: { defer: true, src: 'https://cloud.umami.is/script.js', 'data-website-id': id, 'data-do-not-track': 'true' }, injectTo: 'head' });
      }
      return { html, tags };
    },
  };
}
