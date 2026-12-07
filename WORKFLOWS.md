# Operational workflows

## Weekly review
Friday 8 AM America/Chicago: prepare a private evidence-based review, not automatic publication. Export browser-local Capture work drafts and provide them to the review explicitly. Reconcile ChatGPT, repository, manual and approved external evidence. Confirm delivery, publication and outcomes separately. Approve public-safe narrative and links before committing.

## Artifact registration and editing
Search for existing IDs and destination URLs; inspect possible versions instead of automatically merging. Preserve original dates or leave unknown. Record actual date added separately, including a UTC registered_at timestamp for each new artifact. Recently Added shows the six latest standard records; legacy date-only entries retain their original precision. Verify sharing permission and use live destinations. Use generic thumbnails with explicit placeholder status when no approved preview exists. Export local management changes for reviewed incorporation into the central registry. Preserve pins, associations and unrelated fields. Clear local drafts only after verifying durable publication.

## Build and release
Use a clean checkout of the intended branch. Run python3 scripts/check_registry.py, then python3 scripts/build_site.py /tmp/citl-journal-stage (use a fresh directory outside the checkout). Review generated artifacts, reports and project pages, including curriculum associations, thumbnails, collapsed groups, search results, local edit/export and report evidence. Verify the GitHub Pages deployment independently. Record commit SHA, checks, limitations and rollback target. Never expose credentials or publish private drafts.

## Reporting
Select dates and project; distinguish recorded activity, contextual artifacts and outcome metrics. Do not treat newly registered historical artifacts as newly created work. Browser reports are deterministic; export evidence for AI narrative synthesis and review before sharing.

## Thumbnail acquisition
Use real previews first. Public website screenshot capture is opt-in per verified artifact (thumbnail_capture=approved-public-website, approved public-safe access, Website type, owner-controlled jimwentworth.github.io destination). The deployment build captures the landing page in an isolated anonymous browser with external network requests blocked; screenshots and capture status are written only to the staged site registry. Capture failure leaves the artifact usable and flags the Data Quality queue. Limit twelve eligible captures per build; source records remain pending until a permanent approved thumbnail is supplied. Existing thumbnails are never replaced. Google Docs, Slides, videos and Claude require separately reviewed source previews or labeled placeholders; no private content capture or permissions changes.

## Weekly journal visual evidence
Follow the December 4 entry as the visual reference: embed linked representative artifact thumbnails directly below the related activity, up to three per section, with a linked project thumbnail as fallback when no suitable artifact preview exists. Reuse existing thumbnails, suppress repeat previews within a week, preserve text links and skip unavailable images. Keep private discovery notes separate from the published narrative.
