# Reviewed publication workflow

The footer Publication review page collects local work drafts, artifact registrations, project drafts, ordering and curation preferences. Select records, copy or export the package, and submit it in the private journal chat. The site has no write credentials and cannot publish automatically.

Before committing: inspect current main and central data; verify public-safe links and content, preserve existing identifiers, detect duplicates, reconcile conflicting drafts, and distinguish manual activities from approved weekly entries.

For project drafts, merge approved project fields rather than replace unrelated metadata. If associated_artifact_ids is supplied, reconcile the project's membership in each artifact.projects array; validate key_artifact_ids as a subset. Do not remove hidden or archived associations merely because a dashboard picker excluded them. Remove the temporary associated_artifact_ids field after normalization.

For new artifacts, allocate a stable unique artifact ID, create the artifact-index anchor, preserve destination, type, optional date, tags, collection and project associations. Never invent dates or thumbnail links. Apply reviewed ordering/curation only to known IDs. Manual work drafts belong in the private weekly review until publication is explicitly approved.

Commit the normalized central dataset, check GitHub Actions and verify the published interface. Keep local drafts until confirmation; clear them manually. Do not commit private review packages to the public repository.

Source platform is independent of format and project membership; infer it from the registered destination host, not the AI model that created the resource. Preserve access_status in drafts. Only approved public-safe metadata and links belong in the public dataset. Restricted or unresolved records remain private; do not publish their links or thumbnails even if display is hidden. Never modify sharing permissions as part of registration.

## Artifact metadata edits
The `citl-artifact-edits-v1` batch has `edits` records containing id, title, base and changes. Compare every changed field against its captured base in current main (missing and null are equivalent); stop for review on conflicts. Apply only approved fields to known IDs; preserve original registration timestamps, IDs, anchors and unrelated metadata. When changing date, reconcile year and date_basis; refresh search_text to reflect approved metadata. Validate project references and ensure key-artifact relationships remain consistent. Resolve any overlapping curation or project drafts explicitly. Bulk classification adds associations without removing existing memberships. No review package is automatically published.

### Candidate processor
After explicit human approval, select only metadata edits in Publication review and export privately. Run `python3 scripts/apply_metadata_edits.py /path/to/journal-publication-review.json --approved-public-safe` for dry-run validation. Add `--output /tmp/journal-candidate.json` (a new path outside the repository) to write a candidate. Inspect the diff against current main; confirm source SHA has not changed before committing. The processor rejects stale bases, unknown fields/projects, invalid dates/links, duplicate destinations and removal of key-artifact memberships; a changed destination requires an explicit access_status of "Approved public-safe link". It does not independently verify permissions or publish anything. Mixed packages, additions and weekly entries require separate reviewed processing. Never commit the review package itself. Run `python3 scripts/test_metadata_edits.py` for synthetic regression tests.
