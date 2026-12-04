# feat(gift-cards): add gift card issuing and checkout support

This branch introduces gift cards to ShopLite. Admins can issue gift cards, and customers can optionally apply a gift card code during checkout to cover all or part of the order total. Refunds also correctly return the gift card portion back to the card's balance.

## Changes
- Added GiftCard model and database migration 0004.
- Added POST /gift-cards for admins to issue gift cards and GET /gift-cards/<code> for users to check card balances.
- Updated checkout service to accept an optional gift_card_code, deduct from the gift card balance first, and bypass payment gateway charging if the gift card covers the full order.
- Updated refund_order to return the gift card portion back to the gift card's balance.

## Functions
- `shoplite/api/gift_cards.py::issue` (implemented): Issues a gift card for admins with a specified amount and optional expiration date.
- `shoplite/api/gift_cards.py::balance` (implemented): Returns the JSON representation of the gift card for the given code.
- `shoplite/api/orders.py::place_order` (implemented): Checks out the current user's cart using payment token, shipping pincode, and optional gift card code.
- `shoplite/models/gift_card.py::GiftCard.to_dict` (implemented): Returns a dictionary representation of the gift card.
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Marks an order as payment failed and records the payment attempt amount excluding the gift card portion.
- `shoplite/services/checkout.py::checkout` (implemented): Executes checkout by validating shipping and gift card, reserving stock, optionally charging the payment gateway, and recording payment success.
- `shoplite/services/gift_cards.py::issue_gift_card` (implemented): Creates and persists a new gift card with a randomized code and initial balance.
- `shoplite/services/gift_cards.py::get_gift_card` (implemented): Retrieves a gift card by code or raises a NotFound error.
- `shoplite/services/gift_cards.py::usable_card` (implemented): Validates that a gift card exists, is active, has a non-zero balance, and has not expired.
- `shoplite/services/gift_cards.py::amount_covered` (implemented): Calculates how much of the order total can be covered by the gift card's available balance.
- `shoplite/services/refunds.py::refund_order` (implemented): Refunds a paid or shipped order by refunding the gateway payment and returning funds to the gift card.

## Could not determine
- Nothing.

## Release note
Added gift cards: admins can issue cards via POST /gift-cards, and checkout now accepts an optional gift_card_code to partially or fully pay for orders.
