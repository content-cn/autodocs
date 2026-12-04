# feat(reviews): add review flagging and admin moderation

Introduces review moderation, allowing authenticated customers to flag reviews for reasons like spam or abuse. When a review accumulates three flags, its status changes to hidden and it is excluded from public product listings. Admins can view and manage hidden reviews through an authenticated endpoint.

## Changes
- Added a ReviewFlag model and status column on Review to support moderation flags and hidden statuses.
- Added POST /reviews/<id>/flag endpoint for customers to flag reviews with validation rules.
- Added GET /reviews/hidden endpoint for administrators to list and paginate hidden reviews.
- Updated public review queries and rating summaries to exclude hidden reviews.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a review by ID with a given reason on behalf of the current user and returns its updated status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Lists and paginates reviews that have been hidden by flags, accessible only to administrators.
- `shoplite/services/reviews.py::review_query` (implemented): Builds a query returning published reviews for a product in reverse chronological order.
- `shoplite/services/reviews.py::rating_summary` (implemented): Calculates the review count and average rating for a product considering only published reviews.
- `shoplite/services/reviews.py::flag_review` (implemented): Records a user's flag for a review, validates reasons and permissions, and hides the review if the flag threshold is met.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Builds a query returning hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Stub function for scoring review text with a moderation model.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (POST /reviews/<id>/flag). Three flags hide a review; admins list hidden reviews at GET /reviews/hidden.
