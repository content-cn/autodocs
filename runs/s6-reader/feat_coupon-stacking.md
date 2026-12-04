# feat(coupons): allow stacking one percent and one flat coupon

Orders can now apply up to two coupons concurrently, provided one is a percentage discount and the other is a flat discount. Percent coupons apply first against the subtotal, followed by flat coupons applied to the remainder. The cart validation logic has been updated to prevent multiple coupons of the same kind.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2.
- Added validation to reject multiple coupons of the same kind in a single cart.
- Introduced stack_discounts to apply percent coupons first and then flat coupons to the remaining balance.
- Updated cart quote calculations and added comprehensive test coverage for coupon stacking.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Checks if the cart already contains an applied coupon of the specified kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Validates and attaches a coupon to a user's cart ensuring max coupon limits and unique kinds are respected.
- `shoplite/services/pricing.py::quote_cart` (implemented): Calculates the pricing details and stacked discounts for a given cart.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Sorts applied coupons to process percent discounts first and flat discounts next against the remaining subtotal.

## Could not determine
- Nothing.

## Release note
Orders can use two coupons: one percent and one flat. Percent coupons apply first.
