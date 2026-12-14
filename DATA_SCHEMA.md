# Registry schema (version 1)

Canonical file: data/journal.json. Root arrays: weeks, projects, activities, artifacts, metrics. Stable identifiers are not regenerated when titles change.
- weeks: date (weekly end date or daily entry date), title, optional entry_kind=daily (omitted for weekly entries); journal/YYYY-MM-DD.html is the corresponding route.
- projects: id, name, category, status, objective, progress, next_steps, display. Optional dashboard fields include thumbnail, dashboard_type, workstreams, milestones, next_actions, key_artifact_ids, metric_targets and project-specific visual fields. record_kind=collection excludes a record from strategic project totals.
- activities: id, journal_date, section, project_id (may be unassigned), classification_status, summary, optional artifact_ids for direct evidence.
- artifacts: id, title, description, type, date, year, projects (array of project IDs), collection, destination (usable link), url (internal index anchor), search_text, display, pin_order, thumbnail, source_platform. Optional date_basis, discovered_date, registered_date, registered_at, access_status, thumbnail_status, tags, source_links. Unknown creation dates remain null; discovery is a proxy, not proof of registration or creation. Use explicit registration timestamps for new approved entries.
- metrics: id, project_id, label, value, unit, basis, optional source_artifact_id/source_activity_id. Counts of documentation are not impact measures.

Relationships: artifact.projects -> projects.id; activity.project_id -> projects.id; activity.journal_date -> weeks.date; key_artifact_ids and activity.artifact_ids -> artifacts.id. Multiple artifact project associations are permitted. Preserve all unrelated fields during edits. Display values featured/standard/archived/hidden do not enforce privacy. New fields must be backward-compatible or require an explicit schema migration.

Optional thumbnail_capture=approved-public-website and thumbnail_expected_heading authorize a staged anonymous capture for eligible public websites. The published registry may include thumbnail_captured_at and a generated thumbnail/status not present in source registry; builds do not write back. Missing or failed previews remain reviewable. Existing explicit thumbnails take precedence.
