# feat(reviews): add user flagging and admin moderation for reviews

Introduces review moderation by allowing customers to flag reviews with valid reasons (spam, abusive, off_topic, other). Reaching three flags automatically hides a review from product pages and ratings, while administrators can list and audit all hidden reviews.

## Changes
- Added Alembic migration 0004 to introduce review_flags table and reviews.status column.
- Added POST /reviews/<id>/flag endpoint allowing authenticated customers to flag reviews.
- Added GET /reviews/hidden endpoint for administrators to list hidden reviews.
- Updated public review and rating queries to exclude hidden reviews.
- Added unit tests verifying flagging rules, auto-hiding behavior, and admin restrictions.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a specific review with a given reason on behalf of the current user.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Lists paginated reviews that have been hidden by flags, restricted to administrators.
- `shoplite/services/reviews.py::review_query` (implemented): Returns a query for published reviews for a product ordered by creation date descending.
- `shoplite/services/reviews.py::rating_summary` (implemented): Calculates the review count and average rating for a product considering only published reviews.
- `shoplite/services/reviews.py::flag_review` (implemented): Records a review flag from a user, validating reasons and preventing self-flagging or duplicate flags, and hides the review if the threshold is met.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a query selecting all hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Not implemented placeholder for scoring review text with a moderation model.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (POST /reviews/<id>/flag). Three flags hide a review; admins list hidden reviews at GET /reviews/hidden.
