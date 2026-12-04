# feat(reviews): add customer review flagging and admin moderation queue

This branch implements review moderation by introducing a ReviewFlag model and status field on Review. Customers can flag reviews with a specified reason, and reviews accumulate flags until reaching a threshold that hides them. Admins can view a paginated list of hidden reviews.

## Changes
- Added a database migration (0004) creating the review_flags table and adding a status column to reviews.
- Added ReviewFlag model representing a user's report on a review.
- Added POST /reviews/<int:review_id>/flag endpoint allowing customers to flag reviews.
- Added GET /reviews/hidden endpoint for administrators to list reviews hidden by flags.
- Updated review queries and rating summary computations to filter out hidden reviews.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a specific review if it exists, processing the reason and returning the review's updated status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Returns a paginated list of reviews that have been hidden by flags for admin users.
- `shoplite/services/reviews.py::review_query` (implemented): Builds a query for published reviews for a given product, ordered from newest to oldest.
- `shoplite/services/reviews.py::rating_summary` (implemented): Computes and returns the average rating and review count for published reviews of a product.
- `shoplite/services/reviews.py::flag_review` (implemented): Records a review flag from a user after validating the reason, author, and lack of duplicate flags, hiding the review if the threshold is met.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Builds a query returning hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Placeholder for scoring review text with a moderation model.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (POST /reviews/<id>/flag). Three flags hide a review; admins list hidden reviews at GET /reviews/hidden.
