# CITL Weekly Journal

A public professional portfolio and chronological archive. The site uses GitHub Pages with a staged Python static-site build. Weekly entries are stored in journal/YYYY-MM-DD.md.

## Editorial standards
Publish professional work only. Distinguish development, completion, publication and implementation. Include only verified, public-safe links. Exclude confidential material, personnel matters, identifiable student information and private conversations. Omit uncertain items until approved. Do not commit private notes or drafts containing sensitive information.

## Public deliverable links
Use the actual published HTML artifact, application, presentation, video or other usable work product as the public link, not a GitHub commit, diff, blob, README or repository page. Verify the live destination where feasible; if unavailable, retain the project description without inventing a URL. Keep GitHub commit and repository evidence in private review notes or Git history. Preserve user-approved artifact links and disclose access limitations.

## Development
The authoritative registry is `data/journal.json`. The build (`scripts/build_site.py`) regenerates published views; retained source HTML can differ from deployed pages. Start with [AGENTS.md](AGENTS.md), [DEVELOPMENT.md](DEVELOPMENT.md), [DATA_SCHEMA.md](DATA_SCHEMA.md), [WORKFLOWS.md](WORKFLOWS.md), [ROADMAP.md](ROADMAP.md), and [CHANGELOG.md](CHANGELOG.md). Run `python3 scripts/check_registry.py` before staging a build. Browser-local drafts require reviewed publication; they are not permanent edits.
