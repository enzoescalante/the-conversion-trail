// Walks all 14 stops the way a clinician would: start the walk, jump each puddle, read each brief,
// answer who to ask, find the mistake in each email, play the challenges, fetch each stop's documents,
// take the second chances and the two rests, walk on, and close the matter at the end. On every screen it passes,
// axe-core checks accessibility. The test fails on any serious or critical accessibility issue,
// or on any error the page throws. The full list, minor issues included, is attached to the report.
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];
const BLOCKING = ['serious', 'critical'];

async function state(page) {
  return page.evaluate(() => {
    const m = /^#stop-(\d+)$/.exec(location.hash || '');
    const g = document.getElementById('mapbox');
    return { stop: m ? +m[1] : 1, scr: g.getAttribute('data-scr') || '', prestart: g.classList.contains('prestart'), talking: g.classList.contains('talking') };
  });
}

async function check(page, where, found) {
  const r = await new AxeBuilder({ page }).include('#mapbox').withTags(TAGS).analyze();
  for (const v of r.violations) {
    const k = v.id;
    if (!found[k]) found[k] = { id: v.id, impact: v.impact, help: v.help, helpUrl: v.helpUrl, where: [], targets: new Set() };
    found[k].where.push(where);
    v.nodes.slice(0, 5).forEach((n) => found[k].targets.add(n.target.join(' ')));
  }
}

// the clause behind the puddle: a miss shows that answer's clause and never the fix; the right answer shows the fix,
// and a button switches back to the clause of the first answer
async function redline(page, stop, seen, found) {
  const rl = page.locator('#enc .rl');
  await expect(rl, 'the clause shows after an answer').toBeVisible();
  await expect(rl).toHaveClass(/\bon\b/);
  await page.waitForTimeout(1200);
  const right = await page.locator('#enc .choices .right').count();
  const wrong = await page.locator('#enc .choices .wrong').count(); // the walk tries the answers in order
  const now = `${stop}-${right ? wrong : wrong - 1}`;
  if (!right) {
    await expect(rl).toHaveAttribute('data-rl', now);
    await expect(rl.locator('.rl-gap')).toBeVisible();
    await expect(page.locator('#enc [data-act="rlswap"]'), 'a miss does not offer the fix').toHaveCount(0);
    if (stop === 6) await check(page, 'stop 6 redline, a miss', found);
  } else {
    await expect(rl).toHaveAttribute('data-rl', now);
    if (stop === 4 || stop === 6) await expect(rl.locator('ins')).toBeVisible();
    await expect(rl.locator('.rl-c')).toHaveCount(stop === 9 ? 2 : 1); // the two certificates filed together
    if (stop === 6 || stop === 9) await check(page, `stop ${stop} redline, the fix`, found);
    await page.locator('#enc [data-act="rlswap"]').click();
    await expect(rl).toHaveAttribute('data-rl', `${stop}-0`);
    await page.locator('#enc [data-act="rlswap"]').click();
    await expect(rl).toHaveAttribute('data-rl', now);
  }
  seen.add(`stop ${stop} redline ` + (right ? 'fix' : 'miss'));
  const wide = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(wide, 'no sideways scrolling with the clause open').toBeLessThanOrEqual(0);
}

// six months later: offered once the puddle is solved, on the first wrong answer, with a button to the other side.
// A tap shows the whole scene at once, and the gold button still moves the walk on
const SCENES = { 6: { fix: 1, to: 'August' }, 10: { fix: 1, to: 'September' }, 14: { fix: 1, to: 'March' } };
async function ahead(page, stop, seen, found) {
  await page.locator('#enc [data-act="ahead"]').click();
  const scene = page.locator('#enc .ah');
  await expect(scene).toHaveAttribute('data-scene', `${stop}-0`);
  await expect(scene, 'the scene ends by itself in under five seconds').not.toHaveClass(/\bgo\b/, { timeout: 5000 });
  await expect(scene.locator('.ah-s li')).toHaveCount(3);
  await expect(scene.locator('.ah-h small')).toHaveText(SCENES[stop].to);
  await expect(scene.locator('.btn.primary')).toBeVisible();
  if (stop === 6) await check(page, 'stop 6 six months later, my answer', found);
  const wide = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(wide, 'no sideways scrolling with the scene open').toBeLessThanOrEqual(0);
  await page.locator('#enc [data-act="ahswap"]').click();
  await expect(scene).toHaveAttribute('data-scene', `${stop}-${SCENES[stop].fix}`);
  await scene.locator('.ah-h').click(); // a tap shows it all
  await expect(scene).not.toHaveClass(/\bgo\b/, { timeout: 400 });
  if (stop !== 10) await check(page, `stop ${stop} six months later, the fix`, found);
  await page.locator('#enc [data-act="trap"]').click();
  await expect(page.locator('#enc [data-act="ahead"]')).toBeVisible();
  seen.add(`stop ${stop} six months later`);
}

test('walk the whole trail with accessibility checks', async ({ page }, info) => {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(() => { try { localStorage.setItem('acme-wilma-tour', 'done'); localStorage.setItem('acme-wilma-sound', 'off'); } catch (e) {} });
  await page.goto('./');

  const found = {};
  const seen = new Set();
  await expect(page.locator('#startBtn')).toBeVisible();
  await check(page, 'start screen', found);
  // each screen size walks a company of another size. The phone gets ten members, where the lists are longest and the screen is narrowest
  const size = ['More', 'One', 'Three'][Math.max(0, info.config.projects.findIndex((p) => p.name === info.project.name)) % 3];
  await page.locator('#memPick').getByRole('radio', { name: size, exact: true }).check(); // the round button itself: it lies over its word
  await expect(page.locator('#memPick input:checked')).toHaveCount(1);
  if (size === 'More') { for (let i = 4; i < 10; i++) await page.locator('#memStep [data-mstep="1"]').click(); await expect(page.locator('#memN')).toHaveText('10'); }
  await page.locator('#startBtn').click();

  let s = await state(page);
  expect(s.prestart).toBe(false);
  const visited = new Set([s.stop]);
  let steps = 0;
  let stall = 0;

  while (steps++ < 500) {
    s = await state(page);
    const key = `stop ${s.stop} ${s.scr || 'trail'}`;
    if (!seen.has(key)) { seen.add(key); console.log(`[${info.project.name}] ${key}`); stall = 0; await page.waitForTimeout(250); await check(page, key, found); }
    if (++stall > 40) throw new Error(`stuck at ${key}: 40 presses without reaching a new screen`);
    if (s.scr === 'fin') break;

    const box = s.scr === 'journal' ? '#stops' : s.scr === 'play' ? '#play' : ['trap', 'docs', 'back', 'rest'].includes(s.scr) ? '#enc' : s.scr === '' ? '#quest' : null;
    expect(box, `unexpected screen "${s.scr}" at stop ${s.stop}`).not.toBeNull();

    // a puddle: try the answers in turn until one is right, as a student might
    // the same goes for a second chance and for a challenge
    const option = page.locator('#enc [data-trap]:not([disabled]):visible, #enc [data-back]:not([disabled]):visible, #play [data-bin]:visible, #play [data-ck]:not([disabled]):visible, #play [data-talk]:not([disabled]):visible').first();
    const go = page.locator(`${box} .btn.primary:visible`).first();
    // once, close the last panel of a finished stop and stand there: the park has to go on, with the way on marked
    if (s.scr === 'docs' && !seen.has('a finished stop') && /^Walk on/.test((await go.innerText()).trim())) {
      seen.add('a finished stop');
      await page.locator('#enc [data-act="close"]').click();
      await expect(page.locator('#quest .btn.primary')).toHaveText(/^Walk on/);
      await page.waitForTimeout(2500);
      expect(errors, 'the park goes on at a finished stop').toEqual([]);
      continue;
    }
    if (['trap', 'back', 'play'].includes(s.scr)) {
      // after an answer the screen redraws; wait for either the next step or an answer still to try
      await expect(go.or(option).first(), `nothing to press on the ${s.scr} screen at stop ${s.stop}`).toBeVisible({ timeout: 15000 });
      if (!(await go.count())) {
        await option.click(); stall = Math.max(0, stall - 1);
        if (s.scr === 'trap') {
          if ([4, 6, 8, 9, 11].includes(s.stop)) await redline(page, s.stop, seen, found);
          if (SCENES[s.stop] && !seen.has(`stop ${s.stop} six months later`) && (await page.locator('#enc .choices .right').count())) await ahead(page, s.stop, seen, found);
        }
        continue;
      }
    }

    // the email at the first stop: a wrong guess, then the mistake shown
    const line = page.locator('#stops [data-ln]:not([disabled]):visible').first();
    if (s.stop === 1 && s.scr === 'journal' && !seen.has('stop 1 email') && (await line.count())) {
      seen.add('stop 1 email');
      await check(page, 'stop 1 email', found);
      await line.click();
      await page.locator('#stops [data-act="slipshow"]:visible').click({ timeout: 3000 }).catch(() => {});
      await expect(page.locator('#stops .slipok'), 'the mistake in the first email is shown').toBeVisible();
    }

    // the board holds the gold button back until its questions are answered and the mistake is found or shown
    const ask = page.locator('#stops [data-ask]:not([disabled]):visible').first();
    const show = page.locator('#stops [data-act="slipshow"]:visible').first();
    if (s.scr === 'journal' && !(await go.count())) {
      await expect(go.or(ask).or(show).first(), `nothing to press on the board at stop ${s.stop}`).toBeVisible({ timeout: 15000 });
      if (await ask.count()) { await ask.click(); stall = Math.max(0, stall - 1); continue; }
      if (await show.count()) { await show.click(); continue; }
    }

    // on a phone the field radio covers the task list while it talks; a tap on it lets the clinician go on
    // the radio can finish and hide itself between the look and the tap, so the tap may find nothing; then look again
    if (s.scr === '' && s.talking && !(await go.count())) {
      await page.locator('#radio:visible').click({ timeout: 3000 }).catch(() => {});
      continue;
    }

    await expect(go, `no next step at ${key}`).toBeVisible();
    const label = (await go.innerText()).trim();
    await go.click();
    if (/^Walk on/i.test(label)) {
      try {
        await expect.poll(async () => (await state(page)).stop, { timeout: 15000 }).toBe(s.stop + 1);
      } catch (e) {
        const why = await page.evaluate(() => {
          const g = document.getElementById('mapbox'), q = document.getElementById('quest'), b = q && q.querySelector('.btn.primary');
          const r = b && b.getBoundingClientRect(), top = r && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return { hash: location.hash, scr: g.getAttribute('data-scr'), classes: g.className, quest: q && q.innerText.slice(0, 300),
            button: b && b.outerHTML.slice(0, 200), atButton: top && (top.id || top.className || top.tagName), focus: document.activeElement && (document.activeElement.id || document.activeElement.className) };
        });
        throw new Error(`walking on from stop ${s.stop} did not reach stop ${s.stop + 1} after "${label}": ${JSON.stringify(why)}`);
      }
      visited.add(s.stop + 1);
      await page.waitForTimeout(300);
    }
  }

  const list = Object.values(found).map((v) => ({ ...v, targets: [...v.targets] }));
  const blocking = list.filter((v) => BLOCKING.includes(v.impact));
  const lines = list.length
    ? list.map((v) => `- [${v.impact}] ${v.id}: ${v.help} (on ${v.where.length} screens, first: ${v.where[0]})\n  ${v.targets.slice(0, 3).join('\n  ')}\n  ${v.helpUrl}`).join('\n')
    : 'No accessibility issues found.';
  await info.attach(`accessibility-${info.project.name}.md`, { body: `# Accessibility on ${info.project.name}\n\nScreens checked: ${seen.size + 1}\n\n${lines}\n`, contentType: 'text/markdown' });
  console.log(`[${info.project.name}] screens checked: ${seen.size + 1}\n${lines}`);

  expect([...visited].sort((a, b) => a - b), 'every stop visited').toEqual(Array.from({ length: 14 }, (_, i) => i + 1));
  expect((await state(page)).scr, 'reached the end of the trail').toBe('fin');
  expect(errors, 'errors thrown by the page').toEqual([]);
  expect(blocking.map((v) => `${v.impact} ${v.id}: ${v.help}`), 'serious or critical accessibility issues').toEqual([]);
});
