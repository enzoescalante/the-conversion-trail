# Security

The Conversion Trail is a free teaching game. Players have no accounts and pay nothing. Progress, and any names typed for the Word copies, stay in the player's own browser. Nothing typed on the trail is sent anywhere. Only the feedback form sends what is written in it, through Netlify Forms.

## Report a problem

Please do not open a public issue for a security problem.

1. On this repository's page on GitHub, open the **Security** tab (GitHub may call it **Security and quality**).
2. Press **Report a vulnerability**.
3. Say what you found, where, and how to see it happen.

Only the maintainers can read the report. Do not put real client information in it. This is a volunteer project, so there is no reward and no promised response time, but every report is read.

## What this covers

- The game at https://conversion-trail.netlify.app
- The newest version of the code in this repository

Older versions and copies run by other people are not covered.

## Please do not

- Load test the site or download it over and over. It runs on a free plan with a monthly limit, and that would take it offline for everyone.
- Try to sign in to the editor, or guess a password.

## If you run your own copy

- Keep the Netlify build hook link secret. If it leaks, delete it in Netlify and make a new one.
- Keep editor sign-up set to "Only people I invite". An editor can change every file in the repository, not only the text boxes, so invite only people you would trust with all of it.
- Editor saves put the editor's sign-in email on the change. If your copy is public, so is that email.
