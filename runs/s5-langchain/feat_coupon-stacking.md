# feat(coupons): allow stacking one percent and one flat coupon

This branch updates coupon rules and pricing logic to allow customers to apply up to two coupons per cart, specifically one percent coupon and one flat coupon. Percent coupons are evaluated first against the subtotal, and flat coupons are applied to the remaining amount. Duplicate coupon kinds and duplicate coupon IDs are disallowed.

## Changes
- Increased MAX_COUPONS_PER_ORDER from 1 to 2.
- Added kind_already_applied helper to check if a coupon kind is already attached to a cart.
- Updated apply_coupon to reject carts containing multiple coupons of the same kind or exceeding the maximum coupon limit.
- Added stack_discounts in pricing to sort and apply percent coupons before flat coupons.
- Updated quote_cart to use stack_discounts for calculating cart discounts.
- Added and updated test suites covering coupon stacking behavior and validation.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Returns True if the cart already contains an applied coupon of the given kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a valid coupon to the user's cart after checking duplication limits and redeemability.
- `shoplite/services/pricing.py::quote_cart` (implemented): Calculates the price quote for a cart including stacked coupon discounts and shipping.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Orders applied coupons to evaluate percent coupons first and flat coupons on the remaining subtotal.

## Could not determine
- Nothing.

## Release note
Orders can now use two coupons: one percent and one flat. Percent coupons apply first.
