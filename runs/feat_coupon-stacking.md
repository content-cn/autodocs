# feat(coupons): allow stacking one percent and one flat coupon

This branch permits orders to stack at most two coupons: one percent coupon and one flat coupon. Percent coupons are applied first to the subtotal, followed by flat coupons on the remaining amount. New caps and validation rules ensure discounts do not exceed subtotal or per-coupon safety limits.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2 and added a per-coupon maximum discount cap of Rs 500 (50,000 paise).
- Updated apply_coupon to permit one percent and one flat coupon while rejecting duplicates of the same kind.
- Added validation in remove_coupon requiring a non-empty coupon code string.
- Added coupons_in_cart helper to sort and return applied coupon codes.
- Introduced stack_discounts in pricing to apply percent coupons first and flat coupons to the remainder.

## Functions
- `shoplite/services/coupons.py::times_redeemed` (implemented): Counts paid orders that used the specified coupon.
- `shoplite/services/coupons.py::coupon_discount` (implemented): Calculates coupon discount amount up to the maximum limit and subtotal.
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Returns true if the cart already contains a coupon of the given kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Applies a valid coupon to the user's cart respecting stacking rules and limits.
- `shoplite/services/coupons.py::remove_coupon` (implemented): Removes a specified coupon from the user's cart after validating the code.
- `shoplite/services/coupons.py::coupons_in_cart` (implemented): Returns a sorted list of coupon codes currently in the cart.
- `shoplite/services/pricing.py::quote_cart` (implemented): Calculates the overall price quote for the cart using stacked discounts and shipping rates.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Applies percent coupons first to the subtotal and then flat coupons to the remaining balance.

## Could not determine
- Nothing.

## Release note
Orders can now use two coupons: one percent and one flat. Percent coupons apply first.
