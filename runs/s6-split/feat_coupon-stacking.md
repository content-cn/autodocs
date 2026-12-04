# feat(coupons): allow stacking one percent and one flat coupon

Updates cart and checkout logic to allow up to two coupons per order, provided one is a percentage discount and the other is a flat amount. Percentage discounts are applied first against the full subtotal, and flat discounts are then applied against the remaining balance.

## Changes
- Allow carts to accept up to two coupons as long as they are of different kinds (one percent and one flat).
- Reject addition of a second coupon of the same kind with conflict error code SL-CPN-409.
- Order discounts so that percentage coupons apply to subtotal first, followed by flat coupons against the remaining amount.

## Functions
- `shoplite/services/coupons.py::kind_already_applied` (implemented): Returns True if any coupon currently applied to the cart shares the given kind.
- `shoplite/services/coupons.py::apply_coupon` (implemented): Attaches a coupon to the user's cart if valid and not exceeding the max limit or duplicate kind.
- `shoplite/services/pricing.py::quote_cart` (implemented): Calculates the cart subtotal, stacked coupon discounts, shipping costs, and total price.
- `shoplite/services/pricing.py::stack_discounts` (implemented): Calculates discount amounts by applying percentage coupons first and flat coupons second to the remaining subtotal.

## Could not determine
- Nothing.

## Release note
Orders can use two coupons: one percent and one flat. Percent coupons apply first.
