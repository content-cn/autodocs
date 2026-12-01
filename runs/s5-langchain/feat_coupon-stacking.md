# feat(coupons): allow stacking one percent and one flat coupon per order

This branch updates coupon rules so that an order can apply up to two coupons, provided they are of different kinds (one percent and one flat). Percent coupons are always applied to the full subtotal first, and flat coupons are then applied to the remaining balance.

## Changes
- Increased MAX_COUPONS_PER_ORDER to 2.
- Added kind_already_applied to prevent applying multiple coupons of the same kind to a cart.
- Updated apply_coupon to validate both maximum coupon count and kind uniqueness.
- Added stack_discounts in pricing to ensure percent coupons apply first and flat coupons apply to the remainder.
- Updated quote_cart to use stack_discounts when computing pricing.
- Added comprehensive test coverage for coupon stacking and validation.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): True if the cart already has a coupon of this kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attach a coupon to the user's cart after checking it.
- `shoplite/services/pricing.py::quote_cart` (implemented): Work out what this cart costs right now.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Apply percent coupons first, then flat ones to what is left.

## Could not determine
- Nothing.

## Release note
Orders can use two coupons: one percent and one flat. Percent coupons apply first.
