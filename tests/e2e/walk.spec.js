// Walks all 14 stops the way a clinician would: start the walk, read each brief, jump each puddle,
// fetch each stop's documents, walk on, and close the matter at the end. On every screen it passes,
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

test('walk the whole trail with accessibility checks', async ({ page }, info) => {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(() => { try { localStorage.setItem('acme-wilma-tour', 'done'); localStorage.setItem('acme-wilma-sound', 'off'); } catch (e) {} });
  await page.goto('./');

  const found = {};
  const seen = new Set();
  await expect(page.locator('#startBtn')).toBeVisible();
  await check(page, 'start screen', found);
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

    const box = s.scr === 'journal' ? '#stops' : (s.scr === 'trap' || s.scr === 'docs') ? '#enc' : s.scr === '' ? '#quest' : null;
    expect(box, `unexpected screen "${s.scr}" at stop ${s.stop}`).not.toBeNull();

    // a puddle: try the answers in turn until one is right, as a student might
    const option = page.locator('#enc [data-trap]:not([disabled]):visible').first();
    const go = page.locator(`${box} .btn.primary:visible`).first();
    if (s.scr === 'trap') {
      // after an answer the screen redraws; wait for either the next step or an answer still to try
      await expect(go.or(option).first(), `nothing to press in the puddle at stop ${s.stop}`).toBeVisible({ timeout: 15000 });
      if (!(await go.count())) { await option.click(); continue; }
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
