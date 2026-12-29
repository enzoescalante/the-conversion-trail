/* Phase 2: guided learning.
   The trail page itself is plain script. This module loads after it and hands it three helpers on window:
   TOUR     a first-visit tour of the screen (Driver.js)
   FSRS     the spacing schedule for missed puddle questions (ts-fsrs)
   WORDCOPY fills a Word template with the names a clinician types in (easy-template-x, loaded on first use) */
import { driver } from 'driver.js';
import 'driver.js/dist/driver.css';
import './phase2.css';
import { fsrs, generatorParameters, createEmptyCard, Rating } from 'ts-fsrs';

/* ---------- tour ---------- */
const TOUR_KEY = 'acme-wilma-tour';
let tour = null;

const STEPS = [
  { el: '.h-prog', title: 'Where you are', text: 'The trail stop you are at. Fourteen stops take Acme from LLC to corporation.' },
  { el: '#hVital', title: 'Trail clock', text: 'These bars show your pace against the trail clock. Tap them to open the clock and see every planned date.' },
  { el: '#quest', title: 'Your tasks here', text: 'Jump the puddle, work the notice board, then fetch the documents. The gold button always does the next thing, and it leads back to anything you left open. Some notice boards also hold tools, like the vesting and stock calculators.' },
  { el: '.h-count', title: 'What you have', text: 'How much the client trusts you, treats picked up, documents fetched, and your score. Trust moves with your answers.' },
  { el: '#viewBtn', title: 'Trail map', text: 'Jump to any stop. The dashed ring marks where the trail clock says you should be today.' },
  { el: '#menuBtn', title: 'Menu', text: 'The trail clock, the trail guide, puddle review and the sources. The Esc key opens it too. You can take this tour again from here.' },
  { el: '#next', title: 'Walk on', text: 'When a stop is done, walk to the next one. The arrow keys work too.' }
];

function visible(sel) {
  const e = document.querySelector(sel);
  return e && !e.hidden && e.offsetParent !== null && e.getBoundingClientRect().width > 0 ? e : null;
}

window.TOUR = {
  active: () => !!(tour && tour.isActive()),
  seen: () => { try { return localStorage.getItem(TOUR_KEY) === 'done'; } catch (e) { return true; } },
  start() {
    const steps = STEPS.filter((s) => visible(s.el)).map((s) => ({
      element: s.el,
      popover: { title: s.title, description: s.text }
    }));
    if (!steps.length) return;
    try { localStorage.setItem(TOUR_KEY, 'done'); } catch (e) {}
    tour = driver({
      steps,
      showProgress: true,
      progressText: '{{current}} of {{total}}',
      nextBtnText: 'Next',
      prevBtnText: 'Back',
      doneBtnText: 'Start walking',
      popoverClass: 'trail-tour',
      animate: !matchMedia('(prefers-reduced-motion: reduce)').matches,
      overlayOpacity: 0.55,
      stagePadding: 6,
      stageRadius: 12,
      onDestroyed: () => {
        tour = null;
        const q = document.querySelector('#quest .btn');
        if (q) q.focus({ preventScroll: true });
      }
    });
    tour.drive();
  },
  /* called by the page when a walk begins: shows the tour once per browser */
  /* It waits for the stop's title card to leave first, so the two never share the screen. */
  maybe(delay = 900) {
    if (this.seen()) return;
    const card = document.getElementById('tcard');
    let left = 40;
    const go = () => {
      if (card && card.className !== 'tcard' && left-- > 0) { setTimeout(go, 150); return; }
      if (!this.active() && !document.querySelector('#mapbox').getAttribute('data-scr')) this.start();
    };
    setTimeout(go, delay);
  }
};

/* ---------- spacing schedule ---------- */
/* Short-term steps are off, so a missed question comes back the next day at the earliest, then further apart each time it is answered right. */
const scheduler = fsrs(generatorParameters({ enable_short_term: false }));
const DATES = ['due', 'last_review'];
const toCard = (o) => { const c = { ...o }; DATES.forEach((k) => { if (c[k]) c[k] = new Date(c[k]); }); return c; };
const toPlain = (c) => { const o = { ...c }; DATES.forEach((k) => { if (o[k] instanceof Date) o[k] = o[k].toISOString(); }); return o; };

window.FSRS = {
  /* a question just missed on the trail: logged as a lapse, back tomorrow */
  missed(now = new Date()) {
    return toPlain(scheduler.next(createEmptyCard(now), now, Rating.Again).card);
  },
  /* a review answered: right on the first try, or not */
  review(card, firstTry, now = new Date()) {
    return toPlain(scheduler.next(toCard(card), now, firstTry ? Rating.Good : Rating.Again).card);
  },
  due: (card, now = new Date()) => new Date(card.due) <= now
};

/* ---------- Word copies ---------- */
const TEMPLATES = { engage: 'engage.docx', memc: 'memc.docx', notices: 'notices.docx' };
let etx = null;

window.WORDCOPY = {
  has: (key) => Object.prototype.hasOwnProperty.call(TEMPLATES, key),
  async make(key, data, fileName) {
    if (!this.has(key)) throw new Error('No Word template for ' + key);
    if (!etx) etx = await import('easy-template-x');
    const res = await fetch(new URL('templates/' + TEMPLATES[key], document.baseURI));
    if (!res.ok) throw new Error('Template not found');
    const handler = new etx.TemplateHandler();
    const out = await handler.process(await res.arrayBuffer(), data);
    const blob = new Blob([out], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = fileName;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }
};

window.dispatchEvent(new Event('phase2-ready'));
