# feat(reviews): add review moderation flags and hidden status

This branch introduces customer review moderation by adding a `review_flags` table and a `status` column to reviews. Customers can flag reviews with valid reasons; three flags automatically hide a review from public listings, and administrators can view and manage hidden reviews.

## Changes
- Added Alembic migration 0004 introducing the `review_flags` table and `status` column on `reviews`.
- Added `ReviewFlag` model and `status` field to the `Review` model.
- Added `POST /reviews/<id>/flag` endpoint for authenticated users to report reviews.
- Added `GET /reviews/hidden` admin-only endpoint to list hidden reviews.
- Updated public review queries and rating summary calculation to exclude hidden reviews.
- Added business logic for flag validation, single-flag-per-user enforcement, and automatic hiding upon reaching three flags.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a review with a reason given in the request body and returns its updated status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Lists reviews hidden by flags for authenticated administrators with pagination.
- `shoplite/services/reviews.py::review_query` (implemented): Returns a query for published reviews of a product ordered by newest first.
- `shoplite/services/reviews.py::rating_summary` (implemented): Computes the review count and average rating for a product considering only published reviews.
- `shoplite/services/reviews.py::flag_review` (implemented): Validates the flag reason, checks permissions, records the user's flag on the review, and hides the review if the flag threshold is met.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a query for hidden reviews ordered by ID ascending.
- `shoplite/services/reviews.py::score_review_text` (empty): Stub function for moderation scoring.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (`POST /reviews/<id>/flag`). Three flags hide a review; admins list hidden reviews at `GET /reviews/hidden`.
