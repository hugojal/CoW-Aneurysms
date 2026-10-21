---
name: lit-verify
description: Verify a citation or numeric claim before it enters the project docs or report. Use whenever a paper, threshold or parameter value is about to be cited.
---

# lit-verify

1. Find the record by DOI or title (publisher page, PubMed, PMC). Confirm authors, journal, year, volume/pages.
2. If the claim is a number (e.g. a WSS threshold), find it in the full text or a source quoting it directly. An abstract that does not contain it is not confirmation.
3. Update `docs/04-literature.md`: ✅ confirmed, ⚠️ corrected (say what was wrong), ❓ unverified.
4. Distinguish evidence level: human cohort / animal model / simulation / review.
5. Never cite from memory. If unverifiable, say so.
