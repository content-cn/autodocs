# feat(coupons): allow stacking one percent and one flat coupon

This branch updates coupon rules to permit up to two coupons per order—specifically, one percent coupon and one flat coupon. Percent coupons are applied to the full subtotal first, and flat coupons are then applied against the remaining amount. Duplicate coupon kinds in the same cart are prevented.

## Changes
- Increased maximum coupons per order from 1 to 2.
- Added validation to ensure a cart cannot have two coupons of the same kind (percent or flat).
- Added `stack_discounts` to compute stacked discounts by applying percent coupons first, then flat ones.
- Updated cart summary and quote generation to use stacked discounts.
- Added tests covering coupon stacking, discount limits, and redemption counting.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Returns true if the cart already contains a coupon of the specified kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a coupon to the user's cart after checking limits, existing kinds, and redeemability.
- `shoplite/services/pricing.py::quote_cart` (implemented): Computes the price quote for a cart including subtotal, stacked discounts, shipping, and total.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Applies percent coupons first to the subtotal, followed by flat coupons to the remaining amount.

## Could not determine
- Nothing.

## Release note
Orders can now use up to two coupons (one percent and one flat), with percent coupons applying first.
