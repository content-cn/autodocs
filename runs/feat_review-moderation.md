# feat(reviews): add review moderation and flagging

This branch implements review moderation by introducing a flagging mechanism for customer reviews and an admin-only endpoint to list hidden reviews. When a review receives three flags, its status changes to hidden and it is excluded from product rating calculations.

## Changes
- Added a ReviewFlag model and a status column to the Review model via database migration 0004.
- Added POST /reviews/<id>/fn/flag for customers to report reviews with valid reasons, preventing self-flagging and duplicate flags.
- Added GET /reviews/hidden for administrators to view a paginated list of reviews hidden by flags.
- Updated public review queries and rating summaries to exclude hidden reviews.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a specific review by ID using a given reason provided in the request body.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Returns a paginated list of reviews that have been hidden by flags, restricted to administrators.
- `shoplite/services/reviews.py::review_query` (implemented): Returns a query for published reviews of a product ordered by newest first.
- `shoplite/services/reviews.py::rating_summary` (implemented): Computes and returns the review count and rounded average rating for published reviews of a product.
- `shoplite/services/reviews.py::flag_review` (implemented): Validates and records a user flag on a review, hiding the review if the flag threshold is reached.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a query for hidden reviews ordered by ID in ascending order.
- `shoplite/services/reviews.py::score_review_text` (empty): Placeholder function for future moderation model scoring.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews via POST /reviews/<id>/flag. Three flags hide a review, and administrators can list hidden reviews at GET /reviews/hidden.
