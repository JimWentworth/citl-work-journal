# Artifact Capture Utility — Mac pilot

This experiment is separate from the live journal. It uses a visible Playwright Chromium window and a dedicated local browser profile, not your existing Chrome profile. Sign into Claude manually if necessary. No passwords, cookies or profile files are exported. The capture process does not publish anything.

## Setup on macOS

Install Node.js 22 LTS or newer from https://nodejs.org/ if `node -v` is unavailable. Open Terminal and run:

```sh
git clone --single-branch --branch experiment/artifact-capture-mac https://github.com/jimwentworth/citl-work-journal.git citl-capture-test
cd citl-capture-test/tools/artifact-capture
npm install
npx playwright install chromium
npm run pilot
```

The pilot opens only the first two links. Wait until the desired artifact is visible in the browser, sign in manually if necessary, dismiss overlays, then press Enter in Terminal. Enter s to skip an inaccessible or sensitive page; q to finish. Do not capture login screens or private account details. The utility reads visible text in the page and accessible frames, saves a 1440×900 JPEG screenshot, and proposes a heading, not a verified title. The description evidence is raw visible text for subsequent editorial review.

After testing, run `npm run capture` for all twelve links. Each run has a timestamped folder under captures/ with capture.json and thumbnails/. Review every file before sharing; send only the reviewed folder as a ZIP or send the JSON and thumbnails separately. Do not share the browser profile. The project will not automatically upload or apply anything to GitHub.

## Known limitations

Protected pages and canvas-only interfaces may yield little text; screenshots may contain browser-page interface chrome. Page accessibility and public link access are not established by a signed-in capture. This pilot uses manual confirmation to prevent accidental capture of login or sensitive content. No full-text extraction, automatic AI descriptions, cropping, or publication is implemented in this version.
