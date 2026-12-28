// Decides whether tonight's publish should ask Netlify to build the trail (Phase 5).
// It publishes only when the Netlify build hook is set, something clinicians would see has changed
// since the last publish, and this month's publishes are under the cap that keeps the free plan's
// credits safe. Each publish costs about 15 of the 300 monthly credits; the rest pays for visitors'
// downloads. Everything it needs comes from GitHub itself: no Netlify key is used here.
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';

const hook = process.env.NETLIFY_BUILD_HOOK || '';
const sha = process.env.GITHUB_SHA || '';
const repo = process.env.GITHUB_REPOSITORY || '';
const token = process.env.GITHUB_TOKEN || '';
const cap = Number(process.env.PUBLISH_CAP || 12);
const force = process.env.FORCE === 'true';

// The version Netlify built by itself when the repo was first imported.
const FIRST_PUBLISH = '8c058883cb366539d5a7d7d5be680caf31e75808';

// Files that never change what clinicians see; a change to only these does not need a publish.
const BACKSTAGE = [/^\.github\//, /^tests\//, /^tools\//, /^scripts\/(publish-plan|check-stops)\.mjs$/, /\.md$/, /^playwright\.config\.js$/];

function done(go, reason, extra = {}) {
  console.log(`${go ? 'Publishing' : 'Not publishing'}: ${reason}`);
  if (process.env.GITHUB_OUTPUT) {
    const lines = [`go=${go}`, `reason=${reason}`, ...Object.entries(extra).map(([k, v]) => `${k}=${v}`)];
    fs.appendFileSync(process.env.GITHUB_OUTPUT, lines.join('\n') + '\n');
  }
  if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `**${go ? 'Publishing' : 'Not publishing'}:** ${reason}\n`);
  process.exit(0);
}

async function gh(path) {
  const res = await fetch(`https://api.github.com/repos/${repo}${path}`, {
    headers: { Authorization: `Bearer ${token}`, Accept: 'application/vnd.github+json' },
  });
  if (!res.ok) throw new Error(`GitHub answered ${res.status} for ${path}`);
  return res.json();
}

if (!hook) done(false, 'Netlify is not connected yet (the NETLIFY_BUILD_HOOK secret is not set).');

// Earlier nights that really published: their "Ask Netlify to publish" job succeeded.
const published = [];
try {
  const { workflow_runs: runs } = await gh('/actions/workflows/publish.yml/runs?status=success&per_page=60');
  for (const run of runs) {
    const { jobs } = await gh(`/actions/runs/${run.id}/jobs`);
    if (jobs.some((j) => j.name === 'publish' && j.conclusion === 'success')) published.push(run);
  }
} catch (e) {
  done(false, `could not read earlier publishes from GitHub (${e.message}).`);
}

const lastSha = published[0]?.head_sha || FIRST_PUBLISH;
let changed = [];
try {
  changed = execFileSync('git', ['diff', '--name-only', lastSha, sha], { encoding: 'utf8' }).split('\n').filter(Boolean);
} catch {
  changed = ['(the last published version could not be compared, so publishing to be safe)'];
}
const seen = changed.filter((f) => !BACKSTAGE.some((re) => re.test(f)));
if (!seen.length && !force) done(false, 'nothing clinicians would see has changed since the last publish.');

const monthStart = new Date(Date.UTC(new Date().getUTCFullYear(), new Date().getUTCMonth(), 1));
const thisMonth = published.filter((r) => new Date(r.created_at) >= monthStart).length;
if (thisMonth >= cap) done(false, `already published ${thisMonth} times this month (the cap is ${cap}, to stay inside Netlify's free credits). Changes wait for next month or a manual publish with a higher cap.`);

done(true, `${seen.length || 'no'} changed file(s) clinicians would see; publish ${thisMonth + 1} of up to ${cap} this month.`);
