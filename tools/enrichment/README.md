# Artifact enrichment pilot (macOS)

This is a capture-only proof of concept, not a production agent. It never publishes, changes sharing permissions, submits prompts, or sends extracted content to a model. Browser content is untrusted evidence. All captures require human review.

## Setup
From the repository checkout on your Mac, switch to artifact-enrichment-pilot, then:

```sh
cd tools/enrichment
npm install
npx playwright install chromium
npm run login
npm run pilot
```

Sign in to Claude and Google in the dedicated Chromium windows; press Return in Terminal only after both are ready. Sign-in may be blocked by institutional policies or automated-browser detection. Do not bypass these restrictions. If necessary stop the pilot and report the issue.

The pilot reads one Claude artifact and one notebook from the local registry. Run `npm run batch` after validating the pilot to inspect every registered Claude artifact and notebook automatically. Repeat runs reuse the dedicated session where supported. Browser profile and raw captures stay outside Git under ~/Library/Application Support/CITL Artifact Enrichment. Do not upload the profile or raw captures indiscriminately. Review screenshots and text for sensitive or personal data before sharing. No API key is needed for this capture stage.

Review.json contains candidate titles, visible text and headings across accessible frames, screenshots where available, and error states. A captured status does not prove that the actual artifact loaded; verify the evidence. Generic login UI, cookie banners, canvas-only content, and provider changes may cause incomplete results. This is intentionally a read-only inspection, not an attempt to bypass access controls.

Next phase: after successful capture, design a model-assisted enrichment and redacted approval/export pipeline. No automated AI interpretation, GitHub updates or scheduled run is enabled in this pilot.
