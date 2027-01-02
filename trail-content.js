// Reads the trail's content files at build time and puts them into the page as
// window.TRAIL_CONTENT, before the page's own scripts run.
//
//   content/clinic.json        clinic settings (names, case system, approver)
//   content/stops/*.json       one file per stop, including its "what to ask" list
//   content/ending.json        what the client and the attorney say at trail's end
//   content/members.json       the lines that change when the company does not have three members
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
  'commsLead', 'comms', 'pack', 'hazard', 'auth', 'slip', 'sort', 'check', 'talk', 'redline', 'ahead', 'later'];
const COMMS_KEYS = ['to', 'cc', 'subject', 'body'];
const WHO = { client: 'c', attorney: 'a', partner: 'p', yourself: 's' };
// Tokens the page fills in at run time. Puddle scripts write them as {SIGN}.
const PAGE_TOKENS = ['SIGN', 'EFF'];
// What a line for four to ten members may ask the page to fill in (moreWords in index.html).
const MORE_WORDS = ['count', 'Count', 'a count', 'number', 'lastLetter', 'last member', 'units', 'shares', 'shares, last one 100,000 too high',
  'first shares', 'second shares', 'last units', 'last shares', 'last shares, 50,000 too high'];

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
  // What happens next: the lines written under an answer. Each answer is chosen in turn and what Ink says back is read.
  const trap = { q: q.trim(), o: choices.map((c) => c.text.trim()), a: right[0] };
  const at = story.state.ToJson();
  const next = trap.o.map((_, i) => {
    story.state.LoadJson(at);
    story.ChooseChoiceIndex(i);
    const said = [];
    while (story.canContinue) { const line = story.Continue().trim(); if (line) said.push(line); }
    return said.slice(1).join(' ');
  });
  if (next.some(Boolean)) trap.next = next;
  return { stop: meta.stop, trap };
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
      return x.reply ? [WHO[x.who], x.question, x.reply] : [WHO[x.who], x.question]; // some questions come back with the client's answer
    });
    delete raw.ask;
    if (Array.isArray(raw.pack)) {
      raw.pack = raw.pack.map((p) => (Array.isArray(p) ? p : [p.document, p.status]));
    }
    const s = pick(raw, STOP_KEYS, where);
    if (s.comms) s.comms = pick(s.comms, COMMS_KEYS, `${where} comms`);
    // The mistake to find in the email. If someone rewords that line of the email, the stop simply
    // shows its email with nothing to find, so an edit never stops a publish. npm run check says so.
    for (const k of ['slip', 'sort', 'check', 'talk']) if (s[k] && !(s[k].line || (s[k].items || []).length || (s[k].papers || []).length || (s[k].steps || []).length)) delete s[k];
    if (s.later && !(s.later.at && (s.later.good || s.later.miss))) delete s.later;
    if (s.slip) s.slip = pick(s.slip, ['line', 'wrong', 'why'], `${where} slip`);
    if (s.sort) {
      const bins = s.sort.bins || [];
      (s.sort.items || []).forEach((it) => {
        if (!bins.includes(it.bin)) throw new Error(`${where}: the challenge puts "${it.text}" in "${it.bin}", which is not one of its places (${bins.join(', ')})`);
      });
    }
    if (s.talk) s.talk.steps.forEach((x, j) => {
      const right = (x.options || []).filter((o) => o.right).length;
      if (right !== 1) throw new Error(`${where}: part ${j + 1} of the conversation needs exactly one right answer (found ${right})`);
    });
    // The clause behind the puddle: one version per answer, marked up with [+added+], [-deleted-] and ==key words==.
    if (s.redline) {
      s.redline = pick(s.redline, ['doc', 'heading', 'versions'], `${where} redline`);
      const got = (s.redline.versions || []).map((v) => pick(v, ['answer', 'label', 'heading', 'text', 'also', 'gap', 'mean'], `${where} redline`)).filter((v) => v.text);
      got.forEach((v) => {
        if (got.filter((w) => w.answer === v.answer).length > 1) throw new Error(`${where}: the redline has two versions for answer ${v.answer}`);
        // a second document can sit under the first, such as two certificates filed together
        if (v.also) { v.also = pick(v.also, ['heading', 'text'], `${where} redline`); if (!v.also.text) delete v.also; }
        for (const text of [v.text, v.also && v.also.text].filter(Boolean)) {
          const n = (x) => text.split(x).length - 1;
          if (n('[+') !== n('+]') || n('[-') !== n('-]') || n('==') % 2) throw new Error(`${where}: the redline for answer ${v.answer} has a [+ +], [- -] or == == mark that is not closed`);
        }
      });
      s.redline.versions = got;
      if (!got.length) delete s.redline;
    }
    // Six months later: one short scene per answer, each line said by someone ("Member A: ...").
    if (s.ahead) {
      s.ahead = pick(s.ahead, ['label', 'from', 'to', 'scenes'], `${where} six months later`);
      const got = (s.ahead.scenes || []).map((x) => pick(x, ['answer', 'title', 'lines', 'cost'], `${where} six months later`)).filter((x) => (x.lines || []).length);
      got.forEach((x) => {
        if (got.filter((w) => w.answer === x.answer).length > 1) throw new Error(`${where}: there are two "six months later" scenes for answer ${x.answer}`);
        if (!x.title) throw new Error(`${where}: the "six months later" scene for answer ${x.answer} needs a title`);
        if (x.lines.length > 3) throw new Error(`${where}: the "six months later" scene for answer ${x.answer} has ${x.lines.length} lines, and there is room for three`);
        x.lines.forEach((l) => { if (!/^[^:]{3,24}: \S/.test(l)) throw new Error(`${where}: in the "six months later" scene for answer ${x.answer}, start each line with who says it, such as "Member A: ..."`); });
      });
      s.ahead.scenes = got;
      s.ahead.label = s.ahead.label || 'Six months later';
      s.ahead.from = s.ahead.from || 'February';
      s.ahead.to = s.ahead.to || 'August';
      if (!got.length) delete s.ahead;
    }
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
  stops.forEach((s) => (s.redline ? s.redline.versions : []).forEach((v) => {
    if (!(v.answer >= 1 && v.answer <= traps[s.n].o.length)) throw new Error(`Stop ${s.n}: the redline has a version for answer ${v.answer}, and its puddle has answers 1 to ${traps[s.n].o.length}`);
  }));

  stops.forEach((s) => (s.ahead ? s.ahead.scenes : []).forEach((x) => {
    if (!(x.answer >= 1 && x.answer <= traps[s.n].o.length)) throw new Error(`Stop ${s.n}: there is a "six months later" scene for answer ${x.answer}, and its puddle has answers 1 to ${traps[s.n].o.length}`);
  }));

  // The last words of the client and the attorney. Without the file, the ending simply leaves them out.
  const ef = path.join(dir, 'ending.json');
  const ending = fs.existsSync(ef) ? fill(JSON.parse(fs.readFileSync(ef, 'utf8'))) : {};

  // The lines that read differently when the company does not have three members. The stop files are the three-member story;
  // the page swaps these in when a clinician picks another size on the start page. A blank keeps the three-member line.
  const mf = path.join(dir, 'members.json');
  const members = fs.existsSync(mf) ? (JSON.parse(fs.readFileSync(mf, 'utf8')).lines || []).map(({ more, ...w }) => {
    // {{count}} and the other words for four to ten members are filled in by the page, once it knows the number
    for (const [m, k] of (more || '').matchAll(/\{\{([^{}]+)\}\}/g)) if (!MORE_WORDS.includes(k)) throw new Error(`content/members.json, stop ${w.stop}: unknown placeholder ${m}`);
    return more ? { ...fill(w), more } : fill(w);
  }).filter((w) => w.three && (w.one || w.two || w.more)) : [];

  return { clinic, stops, ask, traps, ending, members };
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
      // Usage counts: only on the published site, and only once an Umami website ID is set
      // in content/site.json ("Site settings" in /admin). Umami counts visits and the trail's events
      // (walk started, stop cleared, puddle missed, trail finished), with no names, answers or cookies.
      const id = readSite(root).umamiWebsiteId;
      // Only visits to the trail's own address (the canonical link in index.html) are counted, so the
      // quality checks, test copies and local pages are not.
      if (!(ctx && ctx.server) && id && process.env.CONTEXT !== 'deploy-preview') {
        const own = /<link rel="canonical" href="https?:\/\/([^/"]+)/.exec(html);
        if (!own) throw new Error('index.html needs its canonical link: visits are counted for that address only');
        tags.push({ tag: 'script', attrs: { defer: true, src: 'https://cloud.umami.is/script.js', 'data-website-id': id, 'data-domains': own[1], 'data-do-not-track': 'true' }, injectTo: 'head' });
      }
      return { html, tags };
    },
  };
}
