# feat(reviews): add review moderation flags and hidden status

Introduces review moderation by allowing customers to flag reviews with specific reasons and hiding reviews once they receive three flags. Adds admin endpoints to list hidden reviews and updates public review queries to exclude hidden content.

## Changes
- Added a ReviewFlag model and database migration for storing review flags with unique per-user constraints.
- Added a review status field ('published' or 'hidden') and updated product review queries and rating summaries to omit hidden reviews.
- Added POST /reviews/<id>/flag endpoint allowing customers to flag reviews (with reason validation, self-flagging prevention, and duplicate prevention).
- Added GET /reviews/hidden endpoint for administrators to list and paginate hidden reviews.

## Functions
- `shoplite/api/reviews.py::flag_review` (implemented): Flags a review by ID with a given reason and returns its updated status and flag count.
- `shoplite/api/reviews.py::list_hidden_reviews` (implemented): Lists and paginates reviews hidden by flags for authenticated administrators.
- `shoplite/services/reviews.py::review_query` (implemented): Returns a query for published reviews for a product ordered by creation date descending.
- `shoplite/services/reviews.py::rating_summary` (implemented): Computes the review count and average rating for a product considering only published reviews.
- `shoplite/services/reviews.py::flag_review` (implemented): Records a user's flag for a review, validating the reason, checking for self-flagging or duplicates, and hiding the review if the flag threshold is reached.
- `shoplite/services/reviews.py::hidden_review_query` (implemented): Returns a query for hidden reviews ordered by ID.
- `shoplite/services/reviews.py::score_review_text` (empty): Placeholder function for scoring review text using a moderation model.

## Could not determine
- Nothing.

## Release note
Customers can flag reviews (`POST /reviews/<id>/flag`). Three flags hide a review; admins list hidden reviews at `GET /reviews/hidden`.
