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
