# Weekly Journal development roadmap

Baseline reviewed December 5, 2026. This document records public-safe technical decisions only; private review notes and unapproved artifacts must remain outside the public repository.

## Architecture

- GitHub Pages publishes static HTML. Journal entries have Markdown and HTML representations; annual archives and project pages provide additional views.
- Artifact cards and search metadata are embedded in `artifacts/index.html`; report data is embedded in `reports/index.html`. This duplication is a maintenance risk.
- `curation.js` stores local display preferences in browser storage and exports publication patches. Local changes are not shared or durable repository edits until committed.
- `report.js` generates period/project/category/keyword reports. It distinguishes recorded activities, resource associations and measured impact.

## Baseline inventory

The reporting dataset contained 516 artifact records, 7 projects, 23 activities and 5 weekly entries. Of the artifacts, 160 had project associations and 16 had recorded dates. Eleven activities lacked project classification. No structured impact metrics were recorded. These are inventory counts, not impact measures or proof of completeness.

## Next development sequence

1. Establish a canonical, versioned data model for artifacts, projects, activities, journal entries and metrics. Preserve stable artifact anchors and approved URLs. Migrate incrementally, validating parity across search, reports and project pages before removing embedded data.
2. Add validation for unique IDs, valid project references, explicit unknown dates, publication status and duplicate URLs. Distinguish created, modified, discovered and published dates; never infer creation dates from import dates.
3. Reconcile unclassified activities and existing artifacts using evidence. Preserve uncertainty and distinguish provisional from approved classifications. Import discovered presentations and documents with public-safe usable links only; avoid duplicate versions unless explicitly related.
4. Improve contextual reporting: period-specific accomplishments, cumulative context, next steps, supporting resources and verified outcome metrics. Keep missing evidence visible. Support print/PDF and accessible output.
5. Provide durable editing through reviewed repository patches rather than exposing write credentials to a static website. Test preservation of pins, hidden/archived records and stable links.
6. Backfill older work from curated compilations after the current inventory and schema are reliable.
7. Defer access-control implementation until requested. A client-side password screen is not genuine protection for publicly hosted files; hidden cards are not confidential.

## Change log

- 2026-12-05: Expanded report keyword matching to summaries, added selected-project coverage disclosure and unclassified narratives, and clarified empty activity selections. Commit `bf79209ea79f370140ee91b330417e06b4a77cc8`. Browser deployment verification remains outstanding.

## Acceptance criteria for future changes

Keep existing navigation, artifact links and thumbnails intact. Search returns individual artifact records. Reports distinguish documentation counts from impact and avoid presenting undated resources as period-specific accomplishments. Do not publish private weekly drafts or restricted source content. Verify changed pages and record tests and limitations in the change log.

## MVP release milestone — December 14, 2026

Goal: demonstrate a functional end-to-end AI-assisted professional archiving and reporting workflow, followed by full operational use in January 2027. Historical completeness is not an MVP requirement.

- Dec 5–7: central data model and migration parity checks.
- Dec 8–9: reconcile existing discovered artifacts and project associations; durable reviewed edits.
- Dec 10–11: contextual reporting and end-to-end weekly review test. Target feature freeze Dec 11.
- Dec 12–13: regression testing, accessibility checks, demonstration preparation.
- Dec 14: MVP demonstration.
- Dec 15–31: feedback and operational transition.
- January 2027: routine professional work capture and reporting.

Release gates: demonstrate capture of AI-assisted and manual activities; reviewed weekly publication; individual artifact search and usable links; project creation and associations; persistent curation through reviewed commits; period/project/category reports with evidence and coverage limitations. Verify published browser behavior. Private drafts must not be published automatically. Access control and historical backfill remain deferred; use only public-safe data.

Demonstration: reconstruct a week of work, retrieve a prior presentation, explore a project, generate a quarterly report, generate a project report. Use a real approved example of AI-assisted synthesis and human review. Evaluate retrieval success, source fidelity, completeness, reporting usefulness and actual effort; do not claim time savings or impact without measurement.

- 2026-12-05: Centralized project listing and report selectors; added local work-capture drafts with copy/export for private review; enabled deployment validation and JS syntax checks. Browser testing and publication workflow integration remain pending.

- 2026-12-05: Shared navigation and footer now render into staged Pages output at build time. Navigation contains Journal, Projects and Artifacts only; Archive, Reports and management tools are in the footer. Existing source HTML remains intact; edit templates for global changes. Build validates shared link targets and component counts. Add artifact registration and project pin ordering remain pending.

- 2026-12-05: Removed project search/category controls; added local project pinning and ordering with reviewed publication export. Added artifact registration drafts (multiple project associations, metadata, duplicate URL check) and shared footer link. No direct public writes from browser; publication integration and browser tests remain pending.

- 2026-12-05: Broadened Presentations to include workshop and other professional presentation materials. Associated 13 previously indexed slide decks and four documented preparation/session activities; delivery remains unverified where not documented. Preserved other project associations and withheld materials.

- 2026-12-05: Build now regenerates artifact cards and report/project snapshots from central data, validates rendered card parity, and refreshes artifact project/year filters. Existing custom project detail pages remain preserved. Approved data edits can add artifact cards without editing source HTML.

- 2026-12-05: Added generated project dashboards at stable URLs, retaining prior customized pages as historical references. Direct artifact destinations, editable local snapshots/workstreams/milestones/next actions, artifact association and key-artifact selection, and separate history. Curriculum coordination seeded with source-grounded planning context; no unverified artifact links added. Publication of local edits still requires reviewed commits. Activity-specific artifact links require explicit artifact_ids.

- 2026-12-05: Seeded remaining project dashboards with evidence-grounded workstreams and next actions; linked Asian American Studies workshop to its registered deck; enabled project-specific report URLs and direct report resource links; added local consolidated publication review and documented normalized commit workflow. No automatic public writes. Browser testing and a real approved publication round trip remain pending.

- 2026-12-05: Enhanced reporting with selection-specific executive highlights, audience/style choices, direct activity evidence and labeled contextual resources, plus an exportable AI synthesis prompt/evidence package. Immediate browser reports are deterministic, not live model output. AI narrative generation remains a separate chat workflow; no API credentials added.

- 2026-12-05: Introduced a format-driven Presentations collection with search, format filter, date/title sorting and title-slide placeholders. Presentation classification retained for historical reports but removed from active project listing; old project URL links to collection. Initial Drive discovery returned 100 candidate deck files with further pages available; no restricted files or thumbnails published without review.
