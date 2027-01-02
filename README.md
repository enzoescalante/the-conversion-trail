# The Conversion Trail

**A free web game that teaches new law school clinic students how a Pennsylvania LLC becomes a Delaware corporation.**

### [Play it now](https://conversion-trail.netlify.app)

Nothing to install, no sign-in, no cost. It runs on a phone, a tablet or a computer.

<a href="https://conversion-trail.netlify.app"><picture><source srcset=".github/media/conversion-trail-preview.avif" type="image/avif"><img src=".github/media/conversion-trail-preview.webp" alt="A silent preview: Wilma, a black Lab in a red harness, walks through a painted autumn park beside the question &quot;How does a student clinician prepare for a company conversion?&quot; She passes four of the 14 trail stops of one hypothetical matter, sits beside an email with one line corrected before it goes out and a question about the order of review, walks a draft past each review, and carries sample documents marked for training only. The closing note says this is for education and is not legal advice." width="100%"></picture></a>

[Download the 50-second demo with sound](https://github.com/enzoescalante/the-conversion-trail/raw/main/.github/media/conversion-trail-demo.mp4) (MP4, 10 MB)

You are the clinician, and Wilma the black Lab knows the way. You take Acme, LLC down a park trail, from the first intake email to the closing letter, and bring it out the far side as Acme, Corp.

## What a student does

Fourteen stops, in three short walks. At each one:

1. **Decide first.** Answer a question before reading anything, and see what a wrong answer does to the client or to the paper.
2. **Work the notice board.** Read the brief, the clinic's steps and the legal work, and pick who to ask about each open point.
3. **Find the mistake.** One line in the stop's email is wrong. Find it before the email goes out.
4. **Fetch the documents.** See a sample of each paper the stop adds to the file, up to 47 in all.

Questions a student misses come back later. The last screen shows what they did well and which stops to walk again, and prints as one page.

## For clinics

- **When to use it:** before a student's first conversion matter, or stop by stop in class.
- **Company size:** pick one to ten members, and the emails, signatures, share numbers and sample papers follow.
- **Practice copies in Word:** the engagement letter, the members' consent and the letter that tells others about the new name.
- **Privacy:** a walk is saved only in the student's own browser, and so are any names typed for the Word copies. Nothing typed on the trail is sent anywhere. Visits, stops cleared, missed questions and finished walks are counted with [Umami](https://umami.is/), without cookies, names or answers. Only the feedback form sends what you write in it.

## What it is not

It is a teaching sample, not legal advice. Acme and its members are invented. Law and fees change, so most points carry a tag that says whether they were checked against an official source, and **Sources and notes** in the game's menu says what was checked and when. Check every step with your supervising attorney.

## Found a mistake?

[Tell us on a short form](https://conversion-trail.netlify.app/feedback/), no account needed, or [open an issue](https://github.com/enzoescalante/the-conversion-trail/issues/new/choose) if you use GitHub. Please leave out anything about a real client. For a security problem, see [SECURITY.md](SECURITY.md) instead.

## Run it on your own computer

You need [Node.js](https://nodejs.org/) 22.12 or newer and a copy of this repository (the green **Code** button, or `git clone`).

```
npm install
npm run dev      # local page at http://localhost:5173, reloads when content changes
npm run edit     # the trail plus the content editor at http://localhost:5173/admin/
npm run check    # says whether the code still builds the stops the same way and the content is sound
npm run build    # finished site in dist/
```

- [How the trail works](docs/how-it-works.md): where everything lives, how to write a question, the art and the tests.
- [Editing and publishing](docs/publishing.md): the no-code editor, and how to put a copy online.

## License

- **Code:** Apache License 2.0 ([LICENSE.md](LICENSE.md)).
- **Text and art:** CC BY-NC-SA 4.0 ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)). Free to share and adapt with credit and under the same license, not for commercial use. Credit as: The Conversion Trail authors.
- **Parts made by others** keep their own licenses, listed in [NOTICE.md](NOTICE.md). One of them, GSAP inside `public/js/vendor.js`, uses its maker's own license, not an open-source one.

The illustrations were generated with Higgsfield, and eight of the landmarks were modeled in Blender.
