# feat(coupons): allow stacking one percent and one flat coupon

Orders can now apply up to two coupons simultaneously, provided one is a percent coupon and the other is a flat coupon. Percent coupons are applied to the full subtotal first, and flat coupons are then applied to the remaining balance. Duplicate coupon kinds in the same cart are prevented.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2 and added a check for duplicate coupon kinds per cart.
- Introduced stack_discounts to apply percent coupons first and flat coupons to the remaining amount.
- Updated cart pricing to compute quote discounts using stacked discounts.
- Added unit tests covering coupon stacking, discount capping, and redemption tracking for stacked coupons.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Returns true if the cart already contains a coupon of the specified kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a coupon to the user's cart after validating that the coupon limit and kind uniqueness constraints are met.
- `shoplite/services/pricing.py::quote_cart` (implemented): Calculates the pricing breakdown for a cart including subtotal, stacked discounts, and shipping.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Applies percent coupons first to the full subtotal and then flat coupons to the remaining amount.

## Could not determine
- Nothing.

## Release note
Orders can use up to two coupons (one percent and one flat), with percent coupons applying first.
