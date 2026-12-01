# feat(coupons): allow coupon stacking (one percent and one flat)

This branch updates the coupon system to allow stacking up to two coupons per order, specifically one percent coupon and one flat coupon. Percent coupons are applied to the subtotal first, and flat coupons apply to the remaining amount. Duplicate coupon kinds in a single cart are prevented.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2 and added kind-based validation to ensure carts contain at most one percent and one flat coupon.
- Added a stack_discounts pricing helper that applies percent coupons first followed by flat coupons against the remaining subtotal.
- Updated cart quote calculations and added comprehensive test coverage for coupon stacking scenarios and redemption limits.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Checks if the cart already contains an applied coupon of the specified kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a coupon to the user's cart after validating that the maximum coupon count and kind uniqueness constraints are satisfied.
- `shoplite/services/pricing.py::quote_cart` (implemented): Calculates the pricing quote for a cart using stacked discounts and computes applicable shipping charges.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Sorts applied coupons to process percent coupons first and then flat coupons against the remaining subtotal.

## Could not determine
- Nothing.

## Release note
Orders can now use two coupons: one percent and one flat. Percent coupons apply first.
