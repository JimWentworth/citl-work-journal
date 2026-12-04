# Professional knowledge repository — v2 architecture

## Scope
Four views of a shared collection: Journal, Projects, Artifacts, Reports. Preserve the current site and URLs until validated migration. Public repository branches are public, not private; only already-public or explicitly approved content belongs here. Private inventory and review notes must stay outside this repository. No automatic publication from this development branch.

## Canonical records
- journal/YYYY-MM-DD.md: approved weekly narrative, sole textual source. Preserve all existing links and wording. Date is period end, not necessarily activity date.
- v2/data/projects.json: stable project IDs, display names, aliases, description, category, status. Project renaming must not change IDs.
- v2/data/activities.json: activity IDs, project IDs, journal date, section anchor, status; references narrative rather than duplicating it.
- v2/data/artifacts.json: stable artifact ID, project ID (nullable), title, type, source locator, live URL (nullable), URL verification status, thumbnail (nullable), parent collection, version lineage, review status, visibility. Repository paths are internal provenance, not reader-facing artifact links. Public metadata must itself be safe to disclose.
- v2/data/metrics.json: unique observation IDs, metric definition, period, value (null when unknown), unit, measurement basis (event, cumulative snapshot, period total), project ID, evidence, attribution (individual/team), verification status. Never sum cumulative snapshots or conflate files with projects or output with impact. No private metrics here.
- archive/YYYY.md: curated historical retrospective, not automatically treated as complete or as individual activity counts.

## Build
Generate static HTML from canonical records. Latest weekly entry plus recent links, permanent weekly URLs, generated annual navigation, project profiles, searchable artifact library and period reports. Existing index.html and archive URLs remain in place until cutover. No paid service required; use standard Markdown and JSON and deterministic Python build. Search can run locally in browser using a generated index. Validate schema, unique IDs, references, local links and visibility before deployment. Build into an isolated output directory, never edit main or change Pages configuration during pilot.

## Ingestion
Discover artifacts from known repositories and public galleries. Distinguish a project, artifact, collection, supporting page, and version. Record actual artifact screenshots, not invented illustrations. Use content hashes for identical files and stable IDs; similar titles or paths are candidates for review, not automatic duplicates. Preserve unresolved artifacts in a review queue; do not assert project assignment or public availability without evidence. Default public library includes approved artifacts only. Never execute unknown HTML with credentials or privileged browser context. Screenshot in sandbox without credentials; avoid capturing sensitive information. Store optimized thumbnails; keep large original assets at their source.

## Pilot and acceptance
Import the 93 entries in GenAI's existing public gallery as candidate records, not 93 distinct projects. Capture inventory completeness and missing metadata. Review representative collections and identify versions, check live URLs and produce actual thumbnails. Migrate five existing weekly Markdown records and three annual retrospectives without content loss. Test search, filters, project timelines, quarterly/annual metrics and build validation. Keep original main deployment until explicitly approved. Update Friday workflow only after successful cutover.

## Reporting
Production, reach, engagement, impact, institutional capacity. Distinguish output counts, reach and outcomes, team vs individual contribution, estimated vs verified, and unknown vs zero. Period reports must expose coverage and evidence, not imply exhaustive accounting. Quarterly and annual views should print cleanly.

## Publication policy
Prefer actual usable HTML, applications, presentations, PDFs, videos and shared artifacts; no commit or source links in public narrative. Preserve approved user links and note access limitations. All new publication requires user approval.
