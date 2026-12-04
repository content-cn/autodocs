# feat(coupons): allow stacking of one percent and one flat coupon

This branch updates coupon rules so that an order can use up to two coupons simultaneously: one percentage-based and one flat-rate coupon. Percent coupons are applied to the cart subtotal first, followed by flat coupons on the remaining amount.

## Changes
- Increased MAX_COUPONS_PER_ORDER from 1 to 2 with kind-based restrictions.
- Added check to prevent applying more than one coupon of the same kind to a cart.
- Implemented discount stacking logic applying percent coupons before flat coupons.
- Updated pricing quote calculations to evaluate stacked coupon discounts.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Checks if the cart already has an applied coupon of the given kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a coupon to the user's cart after validating it against duplicate codes and coupon-kind limits.
- `shoplite/services/pricing.py::quote_cart` (implemented): Computes the pricing quote for the cart using stacked discounts and shipping rates.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Sorts applied coupons to apply percent coupons first and flat coupons to the remaining subtotal.

## Could not determine
- Nothing.

## Release note
Orders can use two coupons: one percent and one flat. Percent coupons apply first.
