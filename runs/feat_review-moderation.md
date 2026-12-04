# feat(reviews): add review moderation via flags and status

This branch introduces a review moderation system where customers can flag reviews with a specific reason. Once a review receives three flags, its status updates to hidden, removing it from public product ratings and listing it for administrators.

## Changes
- Added database migration 0004 introducing the review_flags table and reviews.status column.
- Added POST /reviews/<id>/flag endpoint allowing authenticated customers to flag reviews.
- Added GET /reviews/hidden endpoint for administrators to list reviews hidden by flags.
- Updated public product reviews and rating summaries to exclude hidden reviews.
- Added validation rules ensuring users cannot flag their own reviews multiple times and must provide a valid reason.

## Functions
- `migrations/versions/0004_add_review_moderation.py::upgrade` (implemented): Creates the review_flags table with indexes and foreign keys, and adds the status column to the reviews table.
- `migrations/versions/0004_add_review_moderation.py::downgrade` (implemented): Removes the status column from the reviews table and drops the review_flags table and its indexes.
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a review by ID with a given reason and returns its updated status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Returns a paginated list of hidden reviews for authenticated administrators.
- `shoplite/services/reviews.py::flag_review` (implemented): Records a user flag on a review, validates reasons and permissions, and sets the review status to hidden if the flag threshold is reached.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a database query selecting hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Scores review text with a moderation model.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (POST /reviews/<id>/flag). Three flags hide a review; admins list hidden reviews at GET /reviews/hidden.
