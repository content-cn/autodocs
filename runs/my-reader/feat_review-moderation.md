# feat(reviews): add review moderation and flag workflow

Implement customer review flagging and admin review moderation. Reviews flagged three times are automatically hidden and excluded from public product ratings. Admins can list hidden reviews through an authenticated endpoint.

## Changes
- Add `status` column to `Review` and create the `ReviewFlag` model with database constraints.
- Add `POST /reviews/<id>/flag` endpoint for authenticated users to flag a review with a valid reason.
- Add `GET /reviews/hidden` admin-only endpoint to list hidden reviews.
- Filter out hidden reviews from product review listings and rating summary calculations.
- Add automated tests for flagging validation, threshold hiding, and admin access control.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a review for a given review ID and returns its updated status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Lists paginated reviews hidden by flags for authenticated administrators.
- `shoplite/services/reviews.py::review_query` (implemented): Returns published reviews for a product ordered by creation date descending.
- `shoplite/services/reviews.py::rating_summary` (implemented): Computes the total count and average rating for published reviews of a product.
- `shoplite/services/reviews.py::flag_review` (implemented): Validates and records a user's flag on a review, hiding the review if the flag threshold is reached.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a query for hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Placeholder function for moderation model text scoring.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (`POST /reviews/<id>/flag`). Three flags hide a review; admins list hidden reviews at `GET /reviews/hidden`.
