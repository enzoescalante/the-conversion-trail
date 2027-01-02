# How the trail works

For anyone who wants to change the trail or reuse its parts. To play it or use it in a class, the [front page](../README.md) is all you need.

## Where things live

| Path | What it is |
|---|---|
| `content/stops/01-intake.json` ... `14-close-out.json` | One file per trail stop: title, timing, what the client, clinic and matter do, the email, the document pack, the hazard, the authority line and the "what to ask" list |
| `content/puddles/01-intake.ink` ... `14-close-out.ink` | The puddle question at each stop, written in Ink |
| `content/members.json` | The lines that read differently for a company with one, two, or four to ten members |
| `content/ending.json` | What the client and the attorney say at trail's end, by how much the client trusts the clinician |
| `content/clinic.json` | The clinic's own names: clinic name and short name, case system, who approves intake, the cc line, home and target states |
| `content/site.json` | Site settings: the Umami website ID for usage counts (empty turns them off) |
| `index.html` | The page and its game code |
| `src/phase2.js`, `src/phase2.css` | The tour, puddle review and Word copies |
| `public/templates/` | Word templates for the downloadable copies |
| `admin/index.html`, `public/admin/config.yml` | The content editor (Decap CMS) and its forms |
| `public/` | Images, fonts, the bundled libraries and their licenses, copied to the site unchanged |
| `public/img/ground-green.webp`, `lawn-green.webp` | Patches of the same grass that cover the painted leaves while the scene six months later plays |
| `public/img/2x/` | Sharp copies of the skies, trees, ground, lawn, creek, start screen, finale and map for big screens (see Sharp art below) |
| `trail-content.js` | Reads `content/` at build time and hands it to the page |
| `tests/e2e/`, `playwright.config.js` | The walk of all 14 stops with accessibility checks, and the install and invitation checks (see Quality checks below) |
| `scripts/check-stops.mjs`, `scripts/edit.mjs` | What `npm run check` and `npm run edit` run |
| `.github/workflows/quality.yml` | Runs the walk on GitHub, on three screen sizes at once |
| `netlify.toml`, `.github/workflows/publish.yml`, `scripts/publish-plan.mjs` | Publishing to Netlify once a night (see [publishing.md](publishing.md)) |
| `public/share.jpg` | The picture a chat or an email shows when someone shares the link |
| `tools/landmarks/` | How the landmarks, skies, trees, the gateway on the footbridge and the strips of Wilma's movements were made; nothing in it ships with the trail |
| `tools/wilma-moves/` | How the pictures between Wilma's poses were made; nothing in it ships with the trail |
| `public/feedback/` | The feedback form and its thank-you page (see [publishing.md](publishing.md)) |
| `public/icons/` | The app icon (Wilma), for installing the trail on a phone or computer |
| `tests/fixtures/content`, `tests/fixtures/*-original.json` | A frozen copy of the content and snapshots of the stops, puddles and ask lists it builds, used by `npm run check` to catch code changes. Text saved in the editor needs no snapshot refresh |

### Placeholders in the stop files

- `{{clinicName}}`, `{{clinicShort}}`, `{{caseSystem}}`, `{{approver}}`, `{{clinicCc}}` are filled from `content/clinic.json`. A clinic that uses a different case system changes one line there.
- `{{badge:verified}}`, `{{badge:clinic}}`, `{{badge:inferred}}` become the Verified, Clinic file and Inferred labels.
- `homeState` and `targetState` are used in the Word copies only, because the whole walk is written around a Pennsylvania to Delaware conversion.

### Writing a puddle question

```
---
stop: 11
label: "Organize"
---
The members signed on {SIGN} and the effective date is {EFF}. What date goes on the stock certificates?
* {SIGN}, the signing date.
* The date the LLC was formed.
* {EFF} or later. #correct
```

The question comes first. Each answer is a line starting with `* `, and `#correct` marks the right one (exactly one). The line under an answer, set in two spaces, is what happens next. Start it with a name and that person says it: Member A, Member B, Member C, Your clinic partner or Supervising attorney. Write `{caseSystem}` or another clinic setting in single braces, and `{SIGN}` or `{EFF}` for the dates the trail fills in. Square brackets in an answer show as typed. The build stops with a plain message if a puddle has no correct answer or fewer than two answers.

Stop 10 (the Pennsylvania online filing) and the sample documents are in the page code, not in `content/`. Both take the clinic's name and case system from `content/clinic.json`.

## Guided learning

The walk teaches in these ways. The tour, the puddle review and the Word copies are in `src/phase2.js`, which loads after the page; the rest is in `index.html`.

- **First-visit tour (Driver.js).** Seven short steps over the stop name, trail clock, tasks, counters, map, menu and the walk-on arrow. It shows once per browser, the first time someone starts the walk. The menu's **Take the tour** shows it again.
- **Decide first.** Each stop opens with its puddle question. The notice board (Brief, Moves, Ask, Send) comes after, then any challenge and the documents. The gold button does the next thing and leads back to a question or an email mistake left open. A stop is cleared when nothing on it is open.
- **Trust.** The client's trust (strong, steady or shaky) goes up with a clean jump or a caught mistake, down with a miss, and a second chance wins some back. How a puddle went is remembered in a line at a later stop (`later` in the stop files), and the client and the attorney have a last word at the end (`content/ending.json`).
- **One to ten members.** The start page asks how many members the company has (One, Two, Three, or More with a counter from 4 to 10), and the whole walk follows: emails, signatures, share numbers, sample papers, challenges and the people who write in. The stop files tell the three-member story, and `content/members.json` lists the lines that read differently for one, for two, and for four to ten. Every company has 1,000 units in round numbers that add up (`UNITS` in `index.html`). The answer is fixed once a walk begins. `npm run check` says when a listed line no longer matches its stop.
- **Three walks.** Stops 1 to 4, 5 to 10 and 11 to 14. After stops 4 and 10 a rest screen looks back at the calls made so far.
- **The mistake in the email.** The email at each stop hides one wrong line for the clinician to find. The right line, the wrong one and the reason are in the stop's file under `slip`. If the email is reworded so the line no longer matches, the email simply shows with nothing to find, and `npm run check` says so.
- **Challenges.** Stops 4, 8, 10 and 12 have papers, jobs or questions to sort (`sort`), stop 7 has a packet to cross-check (`check`), and stop 3 has a conversation with the client (`talk`): who sits on the board is the client's decision, so the clinician explains it and asks. With four or more members, the members choose three directors, and the later papers follow. Stop 6 has another: the owners choose the rules on selling shares (`talk`). Four shorter choices, on stock certificates, preferred stock, liability protection and the effective date, are questions to the client at stops 5, 6 and 8 that come back with the client's answer (`reply` on an `ask` entry). Each challenge can be skipped.
- **Redline.** After an answer, a stop can show the real clause for that answer, with added, deleted and key words marked and a note in plain English (`redline` in the stop's file, at stops 4, 6, 8, 9 and 11). A miss shows only that answer's clause. The right answer shows the fix, with a button back to the first answer.
- **Six months later.** Once a puddle is solved, a stop can offer a short scene of what the answer did to the client: a month sign, three people and what it cost (`ahead` in the stop's file, at stops 6 and 10). At stop 14 it is one year later, because the first Delaware report is due the next March 1.
- **Second chance.** A puddle missed on the first try comes back two or more stops later, one a stop, with its answers in another order.
- **Trail's end.** The last screen shows four skills and which stops to walk again, and prints as one page.
- **The people.** `public/img/faces.webp` holds the five faces, painted for the trail with Higgsfield in the same style as Wilma. The people are invented.
- **Puddle review (ts-fsrs).** A puddle question missed on the trail goes on a review list and comes back the next day. Each time it is answered right on the first try it waits longer; a miss brings it back sooner. The list is in the menu under **Puddle review** and is saved in the browser with the walk.
- **Word copies (easy-template-x).** The engagement letter, the members' consent and the notice letter have a **Download a Word copy** button in their sample. The clinician can type the client's names and the clinic's own name first under **Names on the Word copy**; blanks keep the Acme names and the clinic name from the settings.

### Word templates

The templates are ordinary Word files in `public/templates/`. Open one in Word, change the wording, and keep the tags in curly braces:

| Tag | Filled with |
|---|---|
| `{company}`, `{newCompany}` | The company's name before and after the conversion |
| `{memberA}` | Member A, who signs for the company |
| `{greeting}`, `{signLine}`, `{notPeople}`, `{consentTitle}`, `{undersigned}`, `{consents}`, `{signNote}` | Words that change with the number of members |
| `{#signers}` to `{/signers}` | One signature block for each member, with `{name}` |
| `{clinician}` | The clinician's name |
| `{clinicName}` | The clinic's name as typed, or the one in `content/clinic.json` |
| `{homeState}`, `{targetState}` | From `content/clinic.json` |
| `{signDate}`, `{effDate}`, `{today}` | The signing and effective dates from the trail clock, and today |

To give another sample a Word copy, add its template to `public/templates/` and its name to `TEMPLATES` in `src/phase2.js`. `scripts/make-templates.py` rebuilds the first three from scratch.

## Sharp art for big screens

The two skies, the ten trees, the ground, lawn and creek, the start screen, the finale and the map have twice-size copies in `public/img/2x/`.
They were sharpened from the same pictures with Real-ESRGAN's general model (realesr-general-x4v3, BSD 3-Clause license, by Xintao Wang),
run at 4x, scaled down to 2x and saved as WebP. The look is the same; edges and brush strokes are crisper.

The page loads them only on screens that draw the park at 1.4 times its art or more, and not when the browser asks to save data (`HI2X` in `index.html`).
Phones and small windows keep the usual pictures. If a copy fails to load, the usual picture is used.
If you replace one of these pictures in `public/img/`, replace or delete its copy in `public/img/2x/` too, or big screens will show the old art.
Give the new sharp copy a new file name: a visitor's browser keeps the old one under the old name.

Each sky is two pictures (`sky-am1` and `sky-am2` for the morning, `sky-pm1` and `sky-pm2` for the evening) that carry on into each other: the right edge of one is the left edge of the other. Change them as a pair, or a line shows in the sky.

## Landmarks and Wilma's walk

Every gap between two stops has its own landmark: a book box, a well, a park viewer, a painter's easel, beehives, a park clock, a flower cart and a newsstand, beside a hut, a picnic table, a post box and a fountain. Eight of them were modeled in [Blender](https://www.blender.org/) and painted over to match; the scripts are in `tools/landmarks/`. `LM` in `index.html` says which landmark stands after which stop, how tall it is and how far back.

Wilma never jumps from one picture to the next. Between her still pictures lie strips of in-between ones (`wilma12-walk.webp`, `wilma12-down.webp`, `wilma12-play.webp`, `wilma13-leap.webp`), and `MO` in `index.html` always takes her along them, forward or back, from wherever she is. The trot has 28 pictures to a stride. She is one size in every picture: her head measures the same, within 1 percent, trotting, sitting and anywhere in between. The pictures were drawn from her own painted poses; the scripts are in `tools/wilma-moves/`.

The documents of a stop hang on a line between a stake and the marker. The line runs over the puddle. A right answer takes Wilma clear across it (`LEAP` and `leapGo` in `index.html`; `OVER` is how far past the stop she lands). On **Fetch**, the papers roll up as they fly to her, she leaps through them and catches the roll, lands with it in her mouth and tosses it over her shoulder, where it settles under the handle of her red harness (`fetchFx` in `index.html`, with its times in `FT`; the harness is painted by `tools/wilma-moves/harness.py`). Under reduced motion the papers simply leave the line. On phones and tall windows, `artFit` sizes the start page's painting for the room over the words, so her face is never under them.

The park moves with one wind (`gust`): the treetops, shrubs and grass bend as it passes, the clouds drift behind the skyline, water runs in the fountain and the creek, and bees fly at the hives. Under reduced motion all of it stands still, and Wilma goes from stop to stop without walking.

The start page asks only for the pictures the first steps need, about 2.4 MB. The rest are fetched once the walk begins (`moreArt` in `index.html`), so someone who only looks at the start page downloads about half. A walk that is picked up further along asks for its own part of the trail first. The offline helper keeps each picture as it is used, and `keepArt` hands it the ones that were loaded before it was up, so nothing is downloaded twice.

## Quality checks

`npm run test:e2e` walks the whole trail the way a clinician would: start the walk, jump each puddle, read each brief, fetch each stop's documents, walk on, and close the matter at stop 14. It does this three times, as a phone, a tablet and a desktop, using Playwright. Each run is for a company of another size: ten, one and three members. On every screen it passes, axe-core checks accessibility against WCAG 2.2 AA.

The walk fails if any stop is skipped, if the page throws an error, or if axe-core finds a serious or critical issue. Minor and moderate issues are listed in the report but don't fail it.

The same checks run on GitHub before every publish, and whenever someone presses Run workflow under Quality checks (`.github/workflows/quality.yml`), each screen size on its own machine at the same time. They do not run on each push. Each run's reports are saved for 7 days under the run's artifacts as `quality-report-phone`, `quality-report-tablet` and `quality-report-desktop`. To run them on your own computer, install the browser once with `npx playwright install chromium`.
