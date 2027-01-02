# Editing and publishing your own copy

## Edit the content without code

Editors never need GitHub, a terminal or any code. Once the site is on Netlify (see below), an editor opens the trail's web address with `/admin/` on the end, signs in with the email and password they set up from their invitation, picks a stop, a puddle question or the clinic settings, changes the text and presses Publish. The trail shows the change after the next publish.

On your own computer, `npm run edit` opens the same editor at http://localhost:5173/admin/ and saves straight into `content/`; commit the changed files to keep them.

## Put your own copy online

The trail runs on Netlify's free plan. Clinicians only ever open its web address; on a phone or computer they can also install it like an app (Add to Home Screen, or the install button in the browser's address bar), and once a walk has been started online it works without an internet connection, except for form pictures and Word copies not opened yet.

**Why publishing is nightly.** The free plan gives 300 credits a month. Each publish costs about 15, and visitors' downloads use the rest (20 credits per GB). If every save went live at once, 20 saves would use up the month and the site would stop. So Netlify skips the builds a save would start (the `ignore` line in `netlify.toml`; only a pull request gets a build, a free test copy at its own address), and `.github/workflows/publish.yml` runs once a night: if anything clinicians would see changed since the last publish, it walks all 14 stops on phone, tablet and desktop, and only if that passes, presses Netlify's build hook so Netlify builds and publishes. It publishes at most 12 times a month (the `PUBLISH_CAP` repository variable changes this). To publish at once, open Nightly publish under Actions on GitHub and press Run workflow. Changes to tests, these notes, `tools/` or the GitHub workflows never need a publish. GitHub often starts the nightly run hours after its set time, so a change can show around midday instead of first thing in the morning.

The nightly timer is switched off in this repository, so nothing here publishes by itself.

**One-time setup (about 30 minutes):**

1. On this repository's page, press **Fork** to make your own copy. A fork of a public repository is public too.
2. Make a free Netlify account and import your copy from GitHub. Netlify skips the build that would start by itself, because of the `ignore` line above. That is expected; step 5 makes the first one.
3. In Netlify, open the site's build settings, find Build hooks, add one named Nightly for the main branch, and copy the link it shows.
4. In your copy on GitHub, open Settings, Secrets and variables, Actions, press New repository secret, name it `NETLIFY_BUILD_HOOK` and paste the link.
5. Open the Actions tab of your copy and switch workflows on. Then open Nightly publish and press Run workflow. It walks all 14 stops at three sizes before it publishes, so the first publish takes a while. GitHub doesn't charge a public copy for this.
6. When the site is up, press Make public on it in Netlify, so anyone with the address can open it without signing in.
7. Make the links your own. In `index.html`, replace `conversion-trail.netlify.app` with your address in all three places near the top. In your copy on GitHub, open Settings, General, Features and turn on Issues, which GitHub leaves off in a fork. Then replace `enzoescalante/the-conversion-trail` with your copy's name in `index.html`, `README.md` and `.github/ISSUE_TEMPLATE/config.yml`, and the game's address in `README.md` and `SECURITY.md`. Run Nightly publish once more. Until then your links show this site's picture and address, and your players' reports come here.
8. For the editor, open the site in Netlify, then Manage, Users and sign-in. Turn sign-in on, choose "Only people I invite", and under Settings, Advanced, enable Git Gateway.
9. Under People, invite each editor's email. They get an email, choose a password, and land in the editor. An editor can change every file in the repository, not only the text boxes, so invite only people you would trust with all of it. Each Publish also puts the editor's sign-in email on the saved change: in a public copy, everyone can read it.
10. To publish by itself each night, remove the `#` in front of the two `schedule` lines in `.github/workflows/publish.yml`. After 60 days without a change to the repository, GitHub pauses the timer and tells you; one press under Actions starts it again.

The build hook link can only start a build; it can't change or read anything in the Netlify account. If it ever leaks, delete it in Netlify and make a new one. Netlify now only fixes security problems in Git Gateway and no longer recommends it for new sites. It still works; if it ever stops, DecapBridge offers the same email sign-in for the editor.

## Usage counts

Umami Cloud's free Hobby plan counts visits and four trail events: walk started, stop cleared (with the stop number), puddle missed (the stop number, first miss only) and trail finished. It sends no names, answers or cookies, and skips browsers that ask not to be tracked. To turn it on, make a free Umami Cloud account, add the site, and paste its website ID into Site settings in the editor. Counts start after the next nightly publish.

The website ID in this repository is empty, so a copy you publish counts nothing until you add your own. The live trail has its own ID. While your copy counts nothing, take the sentence about counting out of Sources and notes in `index.html` and out of the README. The page's content policy in `netlify.toml` already allows Umami's two addresses. Only visits to the address in the page's canonical link are counted, so test copies and the quality checks are not.

## Feedback

The form at `/feedback/` (`public/feedback/`) needs no account. Netlify Forms collects what people send: in Netlify, open the site, then Forms, and turn on form detection once. The next build finds the form. Under Submission notifications, add your email to get each note as it comes. Look in the spam list now and then, because real notes can land there.
