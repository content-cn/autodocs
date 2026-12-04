# feat(reviews): add customer flag moderation and admin hidden review list

This branch implements review moderation by introducing a review status and a review flagging system. Customers can flag inappropriate reviews with valid reasons, and reviews that receive three flags are automatically hidden from public listings and ratings. Additionally, an admin-only endpoint allows listing all hidden reviews.

## Changes
- Added the ReviewFlag model and review status column via a new Alembic migration.
- Added POST /reviews/<id>/flag endpoint allowing authenticated customers to flag reviews with specific reasons.
- Added GET /reviews/hidden endpoint for administrators to list reviews hidden by flags.
- Updated public review listings and rating summaries to exclude hidden reviews.
- Added unit tests verifying flagging rules, auto-hiding behavior, and admin access controls.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a review with a given reason after validating its existence, and returns its current status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Lists paginated reviews hidden by flags for administrators.
- `shoplite/services/reviews.py::review_query` (implemented): Returns a query for published reviews for a product, ordered newest first.
- `shoplite/services/reviews.py::rating_summary` (implemented): Calculates the average rating and review count for published reviews of a product.
- `shoplite/services/reviews.py::flag_review` (implemented): Validates and records a user's flag on a review, hiding the review if the flag threshold is reached.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a query for hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Scores review text with a moderation model.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (POST /reviews/<id>/flag). Three flags hide a review; admins list hidden reviews at GET /reviews/hidden.
