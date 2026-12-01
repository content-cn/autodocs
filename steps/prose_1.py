"""Step 1: parse the model's prose answer with a regular expression."""

import re

# A pattern written for exactly one layout: a bullet, bold, a backtick,
# an optional module path, the function name and an opening bracket.
PATTERN = re.compile(r"^\* \*\*`(?:[\w.]+\.)?(\w+)\(", re.MULTILINE)

# Three answers the loop really wrote when asked for "the pull request
# description for a reviewer, naming the functions it changes" (shortened).
ANSWERS = {
    "coupon-stacking, run 1 (the one the pattern was written from)": """\
* **`shoplite.services.coupons.kind_already_applied(cart, kind)`** *(New)*
* **`shoplite.services.coupons.apply_coupon(user, code)`** *(Modified)*
* **`shoplite.services.pricing.quote_cart(cart, pincode)`** *(Modified)*
* **`shoplite.services.pricing.stack_discounts(applied, subtotal_paise)`**
  *(New)*
""",
    "review-moderation, run 1 (7 functions changed)": """\
* **API Endpoints (`shoplite/api/reviews.py`):**
  * Added `flag_review(review_id: int)` (`POST
    /reviews/<int:review_id>/flag`): Allows authenticated users to flag a
    review with a reason.
  * Added `list_hidden_reviews()` (`GET /reviews/hidden`): Admin-only
    endpoint to view a paginated list of reviews hidden by flags.
* **Service Layer (`shoplite/services/reviews.py`):**
  * Updated `review_query` and `rating_summary` to filter out hidden
    reviews.
""",
    "coupon-stacking, run 2 (same branch, brackets gone)": """\
* **`shoplite.services.coupons.kind_already_applied`** *(New)*
* **`shoplite.services.coupons.apply_coupon`** *(Modified)*
* **`shoplite.services.pricing.quote_cart`** *(Modified)*
* **`shoplite.services.pricing.stack_discounts`** *(New)*
""",
}

for label, answer in ANSWERS.items():
    found = PATTERN.findall(answer)
    print(f"{label}: found {len(found)} {found}")
