// The trail installs like an app and works offline, and an editor's invitation
// email lands on the editor's sign-in page.
import { test, expect } from '@playwright/test';

test('installable, with the offline helper running', async ({ page, request }) => {
  const res = await request.get('./manifest.webmanifest');
  expect(res.ok()).toBe(true);
  const m = await res.json();
  expect(m.name).toBe('The Conversion Trail');
  expect(m.icons.length).toBeGreaterThanOrEqual(2);
  await page.goto('./');
  const ready = await page.evaluate(() => Promise.race([
    navigator.serviceWorker.ready.then(() => true),
    new Promise((r) => setTimeout(() => r(false), 20000)),
  ]));
  expect(ready, 'offline helper registered').toBe(true);
});

test('an editor invitation goes to the editor sign-in', async ({ page }) => {
  await page.route('**/*identity.netlify.com/**', (r) => r.fulfill({ status: 200, contentType: 'text/javascript', body: '' }));
  await page.route('**/unpkg.com/**', (r) => r.fulfill({ status: 200, contentType: 'text/javascript', body: '' }));
  await page.goto('./#invite_token=example');
  await expect(page).toHaveURL(/\/admin\/#invite_token=example$/);
  expect(await page.locator('link[rel="manifest"]').count(), 'the editor is not part of the app').toBe(0);
});

test('every visit opens on the start page; a saved walk continues or starts over', async ({ page }) => {
  await page.goto('./');
  await expect(page.locator('#startLbl')).toHaveText('Start the walk');
  await expect(page.locator('#newBtn')).toBeHidden();
  // a link to one stop still starts someone new at the beginning, with a second button for that stop
  await page.goto('./#stop-9');
  await expect(page.locator('#startLbl')).toHaveText('Start the walk');
  await expect(page.locator('#newLbl')).toHaveText('Start at stop 9');
  await expect(page.locator('#newBtn')).toBeVisible();
  await page.evaluate(() => localStorage.setItem('acme-wilma-v1', JSON.stringify({ started: 1, cur: 3, seen: {}, trap: {}, rel: {}, ask: {}, act: {}, rev: {}, names: {} })));
  await page.goto('./#stop-3');
  await page.reload();
  const g = page.locator('#mapbox');
  await expect(g).toHaveClass(/prestart/);
  await expect(page.locator('#startLbl')).toHaveText('Continue my walk at stop 3');
  await page.keyboard.press('ArrowRight');
  await expect(page, 'the arrow keys rest while the start page shows').toHaveURL(/#stop-3$/);
  await page.locator('#newBtn').click();
  // starting over is a choice between two plain buttons, and keeping the walk is one of them
  await expect(page.locator('#newLbl')).toHaveText('Erase it and start over');
  await expect(page.locator('#startLbl')).toHaveText('Keep my walk');
  await expect(page.locator('#startBtn'), 'a second Enter keeps the walk').toBeFocused();
  await page.locator('#startBtn').click();
  await expect(page.locator('#startLbl')).toHaveText('Continue my walk at stop 3');
  await page.locator('#newBtn').click();
  await page.locator('#newBtn').click();
  await expect(page.locator('#startLbl')).toHaveText('Start the walk');
  await expect(page.locator('#newBtn')).toBeHidden();
  await expect(g).toHaveClass(/prestart/);
});

// The host puts its own label on the window's bottom right corner, on top of the page. The trail has to
// end above it, so the label never covers a button. A stand-in of the same size is used here: on the
// start page, on the trail and on a notice board, nothing of the trail may lie under it.
test("the host's corner label covers nothing on the trail", async ({ page }, info) => {
  await page.addInitScript(() => { try { localStorage.setItem('acme-wilma-tour', 'done'); localStorage.setItem('acme-wilma-sound', 'off'); } catch (e) {} });
  await page.goto('./');
  await expect(page.locator('#startBtn')).toBeVisible();
  expect(await page.evaluate(() => window.__keep()), 'no label, no room kept').toBe(0);

  await page.evaluate(() => {
    const f = document.createElement('iframe');
    f.id = 'hostLabel';
    f.title = 'Stand-in for the host label';
    f.srcdoc = '<body style="margin:0;height:100vh;display:grid;place-items:center"><button style="font:600 13px system-ui,sans-serif;color:#fff;background:#0e1e25;border:0;border-radius:99px;padding:10px 16px;white-space:nowrap">Host label (stand-in)</button></body>';
    f.style.cssText = 'position:fixed;right:0;bottom:0;width:201px;height:64px;border:0;z-index:2147483647;color-scheme:light';
    document.body.appendChild(f);
  });
  await expect.poll(() => page.evaluate(() => window.__keep()), { message: 'room kept for the label' }).toBe(64);

  // everything of the trail that lies under the label, and where the trail ends
  const look = async (where) => {
    await page.waitForTimeout(400);
    const seen = await page.evaluate(() => {
      const f = document.getElementById('hostLabel'), r = f.getBoundingClientRect(), g = document.getElementById('mapbox').getBoundingClientRect(), under = new Set();
      for (let x = r.left + 2; x < r.right; x += 12) for (let y = r.top + 2; y < r.bottom; y += 10) {
        for (const e of document.elementsFromPoint(x, y)) if (e !== f && e.closest('.game')) under.add(e.id || String(e.className) || e.tagName);
      }
      return { under: [...under], labelTop: Math.round(r.top), trailBottom: Math.round(g.bottom) };
    });
    await info.attach(`label-${where}-${info.project.name}.png`, { body: await page.screenshot(), contentType: 'image/png' });
    expect(seen.under, `parts of the trail under the label on the ${where}`).toEqual([]);
    expect(seen.trailBottom, `the trail ends above the label on the ${where}`).toBeLessThanOrEqual(seen.labelTop);
  };

  await look('start page');

  await page.locator('#startBtn').click();
  const g = page.locator('#mapbox');
  await expect(g).not.toHaveClass(/prestart/);
  await look('trail');
  await expect(page.locator('#next'), 'the walk arrow can be pressed').toBeVisible();
  await page.locator('#next').click({ trial: true });

  // open the notice board the way a clinician would; on a phone the field radio talks first.
  // The puddle's question comes before the board: try its answers in turn, then press the gold button under the right one
  const go = page.locator('#quest .btn.primary:visible, #enc .btn.primary:visible').first();
  const answer = page.locator('#enc [data-trap]:not([disabled]):visible').first();
  for (let i = 0; i < 30 && (await g.getAttribute('data-scr')) !== 'journal'; i++) {
    if (await go.count()) await go.click({ timeout: 3000 }).catch(() => {});
    else if (await answer.count()) await answer.click({ timeout: 3000 }).catch(() => {});
    else await page.locator('#radio:visible').click({ timeout: 3000 }).catch(() => {});
    await page.waitForTimeout(300);
  }
  await expect(g).toHaveAttribute('data-scr', 'journal');
  await look('notice board');
  await page.locator('#stops .j-foot .btn.primary').click({ trial: true });

  // without the label the trail takes the whole window again
  await page.evaluate(() => document.getElementById('hostLabel').remove());
  await expect.poll(() => page.evaluate(() => window.__keep()), { message: 'room given back' }).toBe(0);
});
