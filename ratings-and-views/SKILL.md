---
name: ratings-and-views
description: Explains how DocVault tracks PDF views and device ratings. Use when changing RatingController, view counting, or rating summaries.
---
# Ratings and Views

## Rules
- There is one `pdfRatings` row per device and PDF.
- The first `add-pdf-view` call inserts the row. Later calls add `1` to `ViewCount`.
- `update-rating` sets the rating on the existing row and does nothing if that device never viewed the PDF.
- `get-not-rated-pdf` returns viewed-but-unrated PDFs, oldest first, which drives rating prompts.
- The summary averages ratings per PDF and ignores deleted PDFs (`IsDeleted = 1`).
- No range validation exists for ratings today—ask before adding one.
