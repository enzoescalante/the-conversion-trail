# The Conversion Trail

An interactive teaching walk for transactional law clinicians: a new clinician walks Acme, LLC (a Pennsylvania LLC) down a park trail with Wilma the black Lab and brings it out as Acme, Corp. (a Delaware corporation). Fourteen stops, each with a brief, moves, who to ask, an email to copy, a question and sample documents.

Acme and its members are invented. This is a teaching sample, not legal advice.

## See it in 43 seconds

[![A short preview of the walk: Wilma on the start page, a mud puddle question, the built-in tools, the trail map and the trail on three screens](.github/media/conversion-trail-preview.webp)](.github/media/conversion-trail-demo.mp4)

[Watch the full demo with sound](.github/media/conversion-trail-demo.mp4) (43 seconds), or walk the trail yourself at [conversion-trail.netlify.app](https://conversion-trail.netlify.app). It is free and needs no sign-in. The video was filmed in mid-December, so the park looks fuller now, and Wilma moves more smoothly, than it does there.

## Run it

```
npm install
npm run dev      # local page at http://localhost:5173, reloads when content changes
npm run build    # finished site in dist/
npm run edit     # the trail plus the content editor at http://localhost:5173/admin/
npm run check    # confirms the code still builds the stops, puddle questions and ask lists the same way, and that the content is sound
```

## Edit the content without code

Editors never need GitHub, a terminal or any code. Once the site is on Netlify (see Publishing below), an editor opens the trail's web address with `/admin/` on the end, signs in with the email and password they set up from their invitation, picks a stop, a puddle question or the clinic settings, changes the text and presses Publish. The trail shows the change the next morning.

On your own computer, `npm run edit` opens the same editor at http://localhost:5173/admin/ and saves straight into `content/`; commit the changed files to keep them.

## Where things live

| Path | What it is |
|---|---|
| `content/stops/01-intake.json` ... `14-close-out.json` | One file per trail stop: title, timing, what the client, clinic and matter do, the email, the document pack, the hazard, the authority line and the "what to ask" list |
| `content/puddles/01-intake.ink` ... `14-close-out.ink` | The puddle question at each stop, written in Ink |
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
| `netlify.toml`, `.github/workflows/publish.yml`, `scripts/publish-plan.mjs` | Publishing to Netlify once a night (see Publishing below) |
| `public/share.jpg` | The picture a chat or an email shows when someone shares the link |
| `tools/landmarks/` | How the landmarks, skies, trees, the gateway on the footbridge and Wilma's newer strips were made; nothing in it ships with the trail |
| `tools/wilma-moves/` | How the pictures between Wilma's poses were made; nothing in it ships with the trail |
| `public/icons/` | The app icon (Wilma), for installing the trail on a phone or computer |
| `tests/fixtures/content`, `tests/fixtures/*-original.json` | A frozen copy of the content and snapshots of the stops, puddles and ask lists it builds, used by `npm run check` to catch code changes. Text saved in the editor needs no snapshot refresh |

### Placeholders in the stop files

- `{{clinicName}}`, `{{clinicShort}}`, `{{caseSystem}}`, `{{approver}}`, `{{clinicCc}}` are filled from `content/clinic.json`. A clinic that uses a different case system changes one line there.
- `{{badge:verified}}`, `{{badge:clinic}}`, `{{badge:inferred}}` become the Verified, Clinic file and Inferred labels.
- `homeState` and `targetState` are recorded in `clinic.json` but not yet used, because the whole walk is written around a Pennsylvania to Delaware conversion.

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

Still in the page code: the rewritten stop 10 (Pennsylvania online filing) and the sample document pictures. Both now take the clinic's name and case system from `content/clinic.json`.

## Sharp art for big screens

The two skies, the ten trees, the ground, lawn and creek, the start screen, the finale and the map have twice-size copies in `public/img/2x/`.
They were sharpened from the same pictures with Real-ESRGAN's general model (realesr-general-x4v3, BSD 3-Clause license, by Xintao Wang),
run at 4x, scaled down to 2x and saved as WebP at quality 88. The look is the same; edges and brush strokes are crisper.

The page loads them only on screens that draw the park at 1.4 times its art or more, and not when the browser asks to save data (`HI2X` in `index.html`).
Phones and small windows keep the usual pictures. If a copy fails to load, the usual picture is used.
If you replace one of these pictures in `public/img/`, replace or delete its copy in `public/img/2x/` too, or big screens will show the old art.
Give the new sharp copy a new file name: a visitor's browser keeps the old one under the old name.

Each sky is two pictures (`sky-am1` and `sky-am2` for the morning, `sky-pm1` and `sky-pm2` for the evening) that carry on into each other: the right edge of one is the left edge of the other. Change them as a pair, or a line shows in the sky.

## Landmarks and Wilma's walk

Every gap between two stops has its own landmark: a book box, a well, a park viewer, a painter's easel, beehives, a park clock, a flower cart and a newsstand, beside the hut, picnic table, post box and fountain that were there before. The eight newer ones were modeled in [Blender](https://www.blender.org/) and painted over to match; the scripts are in `tools/landmarks/`. `LM` in `index.html` says which landmark stands after which stop, how tall it is and how far back.

Wilma never jumps from one picture to the next. Between her still pictures lie strips of in-between ones (`wilma12-walk.webp`, `wilma12-down.webp`, `wilma12-play.webp`), and `MO` in `index.html` always takes her along them, forward or back, from wherever she is. The trot has 28 pictures to a stride. She is one size in every picture: her head measures the same, within 1 percent, trotting, sitting and anywhere in between. The pictures were drawn from her own painted poses; the scripts are in `tools/wilma-moves/`.

The documents of a stop hang on a line between a stake and the marker. On **Fetch**, they roll up as they fly to Wilma, she leaps and catches the roll, lands with it in her mouth and tosses it over her shoulder, where it settles under the handle of her red harness (`fetchFx` in `index.html`, with its times in `FT`; the harness is painted by `tools/wilma-moves/harness.py`). Under reduced motion the papers simply leave the line. On phones and tall windows, `artFit` sizes the start page's painting for the room over the words, so her face is never under them.

The park moves with one wind (`gust`): the treetops, shrubs and grass bend as it passes, the clouds drift behind the skyline, water runs in the fountain and the creek, and bees fly at the hives. Under reduced motion all of it stands still, and Wilma goes from stop to stop without walking.

The start page asks only for the pictures the first steps need, about 1.9 MB, and fetches the rest while the clinician reads. A walk that is picked up further along asks for its own part of the trail first.

## Guided learning

`src/phase2.js` loads after the page and adds three things.

- **First-visit tour (Driver.js).** Seven short steps over the stop name, trail clock, tasks, counters, map, menu and the walk-on arrow. It shows once per browser, the first time someone starts the walk. The menu's **Take the tour** shows it again.
- **Decide first.** Each stop opens with its puddle question. The notice board (Brief, Moves, Ask, Send) comes after, then any challenge and the documents. The gold button does the next thing and leads back to a question or an email mistake left open. A stop is cleared when nothing on it is open; walks saved before that rule keep the stops they had cleared.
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

## Quality checks

`npm run test:e2e` walks the whole trail the way a clinician would: start the walk, read each brief, jump each puddle, fetch each stop's documents, walk on, and close the matter at stop 14. It does this three times, as a phone, a tablet and a desktop, using Playwright. Each run is for a company of another size: one, two and three members. On every screen it passes, axe-core checks accessibility against WCAG 2.2 AA.

The walk fails if any stop is skipped, if the page throws an error, or if axe-core finds a serious or critical issue. Minor and moderate issues are listed in the report but don't fail it.

The same checks run on GitHub before every publish, and whenever someone presses Run workflow under Quality checks (`.github/workflows/quality.yml`), each screen size on its own machine at the same time. They do not run on each push, which saves GitHub's free build minutes. Each run's reports are saved for 7 days under the run's artifacts as `quality-report-phone`, `quality-report-tablet` and `quality-report-desktop`. The first clean run, on December 13, 2026, walked 58 screens at each size with no accessibility issues found. To run them on your own computer, install the browser once with `npx playwright install chromium`.

## Publishing

The trail lives on Netlify's free plan. Clinicians only ever open its web address; on a phone or computer they can also install it like an app (Add to Home Screen, or the install button in the browser's address bar), and after the first visit it works without an internet connection.

**Why publishing is nightly.** The free plan gives 300 credits a month. Each publish costs about 15, and visitors' downloads use the rest (20 credits per GB). If every save went live at once, 20 saves would use up the month and the site would stop. So Netlify skips the builds a save would start (the `ignore` line in `netlify.toml`; only a pull request gets a build, a free test copy at its own address), and `.github/workflows/publish.yml` runs once a night: if anything clinicians would see changed since the last publish, it walks all 14 stops on phone, tablet and desktop, and only if that passes, presses Netlify's build hook so Netlify builds and publishes. It publishes at most 12 times a month (the `PUBLISH_CAP` repository variable changes this). To publish at once, open Nightly publish under Actions on GitHub and press Run workflow. Changes to tests, these notes, `tools/` or the GitHub workflows never need a publish. GitHub often starts the nightly run hours after its set time, so a change can show around midday instead of first thing in the morning.

The nightly timer is switched off in this repository. To turn it on in your own copy, remove the `#` in front of the two `schedule` lines in `.github/workflows/publish.yml`.

**One-time setup (the site owner, about 30 minutes):**

1. Make a free Netlify account and import this repo from GitHub. Netlify builds it once by itself.
2. In Netlify, open the site, then Manage, Users and sign-in. Turn sign-in on, choose "Only people I invite", and under Settings, Advanced, enable Git Gateway.
3. Under People, invite each editor's email. They get an email, choose a password, and land in the editor.
4. In Netlify, open the site's build settings, find Build hooks, add one named Nightly for the main branch, and copy the link it shows.
5. In this GitHub repo, open Settings, Secrets and variables, Actions, press New repository secret, name it `NETLIFY_BUILD_HOOK` and paste the link. From the next night on, changes publish by themselves.
6. When the trail is ready for clinicians, press Make public on the Netlify site, so anyone with the address can open it without signing in.

The build hook link can only start a build; it can't change or read anything in the Netlify account. If it ever leaks, delete it in Netlify and make a new one. Netlify marks Git Gateway as kept for security fixes only. It still works; if it ever stops, DecapBridge offers the same email sign-in for the editor.

## Usage counts

Umami Cloud's free Hobby plan counts visits and four trail events: walk started, stop cleared (with the stop number), puddle missed (the stop number, first miss only) and trail finished. It sends no names, answers or cookies, and skips browsers that ask not to be tracked. To turn it on, make a free Umami Cloud account, add the site, and paste its website ID into Site settings in the editor. Counts start after the next nightly publish.

## Good to know before you reuse it

- GSAP (inside `public/js/vendor.js`) uses its maker's own license, not an open-source one.
- The illustrations were generated with Higgsfield; under the plan held by The Conversion Trail authors, the authors own them and may use them commercially.

## License

Code is under the Apache License 2.0 ([LICENSE.md](LICENSE.md)). The trail's text and art are under CC BY-NC-SA 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)). Parts made by others keep their own licenses, listed in [NOTICE.md](NOTICE.md). Credit as: The Conversion Trail authors.
