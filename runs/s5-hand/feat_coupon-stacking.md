# feat(coupons): allow stacking one percent and one flat coupon

Orders can now apply up to two coupons concurrently, provided one is a percent coupon and the other is a flat coupon. Percent coupons are applied to the full subtotal first, and flat coupons apply to the remaining balance. Cart validation ensures that duplicate coupon kinds cannot be applied to the same order.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2 and updated coupon application to allow one percent and one flat coupon per cart.
- Added a helper `kind_already_applied` to check if a coupon kind is already attached to a cart.
- Added `stack_discounts` to compute stacked pricing where percent coupons apply first and flat coupons apply to the remainder.
- Updated `quote_cart` to use `stack_discounts` when calculating price quotes.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Checks whether a cart already contains an applied coupon of the specified kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a validated coupon to the user's cart if coupon limits and kinds allow.
- `shoplite/services/pricing.py::quote_cart` (implemented): Computes the price quote for a cart by stacking discounts and calculating shipping.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Calculates stacked discounts by applying percent coupons first, followed by flat coupons to the remaining balance.

## Could not determine
- Nothing.

## Release note
Orders can use two coupons: one percent and one flat. Percent coupons apply first.
