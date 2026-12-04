# feat(coupons): allow coupon stacking with one percent and one flat coupon

This branch allows orders to use up to two coupons simultaneously: one percentage coupon and one flat coupon. Percentage coupons are applied first against the full subtotal, and flat coupons are applied to the remaining balance. The system prevents applying two coupons of the same kind to a single order.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2 and added validation to ensure at most one coupon of each kind (percent and flat) can be applied.
- Added stack_discounts to calculate cumulative discount amounts by applying percentage coupons first and flat coupons on the remaining subtotal.
- Updated cart pricing and quote calculations to use stacked discounts.
- Added and updated test cases covering coupon stacking, discount ordering, subtotal limits, and redemption limits for stacked coupons.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Returns True if the cart already has a coupon of the specified kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a coupon to the user's cart after validating that limits and kind uniqueness are respected.
- `shoplite/services/pricing.py::quote_cart` (implemented): Computes the pricing quote for the cart including stacked coupon discounts and shipping.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Applies percentage coupons first to the subtotal, then flat coupons to the remaining amount, returning a list of discount tuples.

## Could not determine
- Nothing.

## Release note
Orders can now use two coupons: one percent and one flat. Percent coupons apply first.
