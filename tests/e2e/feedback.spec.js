// The feedback form: the trail links to it, it works by keyboard and on a phone, and it sends what was typed.
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const clean = async (page) => {
  const r = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze();
  expect(r.violations.map((v) => v.id)).toEqual([]);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), 'no sideways scrolling').toBeLessThanOrEqual(0);
};

test('the start page and the menu lead to the form', async ({ page }, info) => {
  await page.addInitScript(() => { try { localStorage.setItem('acme-wilma-tour', 'done'); localStorage.setItem('acme-wilma-sound', 'off'); } catch (e) {} });
  await page.goto('./');
  await expect(page.locator('.st-note a')).toBeInViewport();
  await info.attach(`start-${info.project.name}.png`, { body: await page.screenshot(), contentType: 'image/png' });
  await page.goto('./#stop-3');
  await page.evaluate(() => localStorage.setItem('acme-wilma-v1', JSON.stringify({ started: 1, cur: 3, seen: {}, trap: {}, rel: {}, ask: {}, act: {}, rev: {}, names: {} })));
  await page.reload();
  await page.locator('#startBtn').click();
  await page.locator('[data-act="menu"]:visible').first().click();
  const link = page.locator('.m-list a');
  await expect(link).toBeVisible();
  await page.waitForTimeout(900);
  await link.focus();
  const [form] = await Promise.all([page.waitForEvent('popup'), page.keyboard.press('Enter')]);
  await expect(form.locator('#stop')).toHaveValue('3');
});

test('the form sends what was typed', async ({ page }, info) => {
  let sent = null;
  await page.route('**/feedback/thanks/', (r) => { if (r.request().method() !== 'POST') return r.continue(); sent = new URLSearchParams(r.request().postData()); return r.fulfill({ status: 200, contentType: 'text/html', body: '<h1>Thank you</h1>' }); });
  await page.goto('./feedback/?stop=99');
  await expect(page.locator('#stop'), 'an unknown stop is ignored').toHaveValue('');
  await clean(page);
  await page.getByRole('button', { name: 'Send' }).click();
  expect(sent, 'an empty form is not sent').toBeNull();
  await page.locator('#message').fill('Stop 6 lost me.');
  await page.locator('#stop').selectOption('6');
  await page.getByLabel('Maybe').check();
  await page.getByLabel(/You may quote me/).check();
  await page.getByRole('button', { name: 'Send' }).click();
  await expect(page.locator('h1')).toHaveText('Thank you');
  expect(Object.fromEntries(sent)).toMatchObject({ 'form-name': 'trail-feedback', website: '', message: 'Stop 6 lost me.', stop: '6', 'would-use': 'Maybe', 'may-quote': 'Yes' });
  await page.unroute('**/feedback/thanks/');
  await page.goto('./feedback/thanks/');
  await clean(page);
});
