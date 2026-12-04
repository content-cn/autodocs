# fix(stock): prevent stock race conditions and release failed payment holds immediately

This branch fixes a concurrency bug during checkout stock reservation by executing a conditional UPDATE in the database. It also changes failed or gateway-error payment flows to release reserved stock immediately instead of waiting for the 15-minute TTL expiry.

## Changes
- Replaced separate stock check and write operations with a single conditional UPDATE statement in `try_reserve` to prevent race conditions during parallel checkouts.
- Updated `record_failed_payment` to immediately release order stock holds upon payment failure or gateway error.
- Updated and expanded test cases to verify immediate hold release on declined/failed payments and concurrent stock updates.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Releases order stock holds, sets order status to payment failed, and saves the payment attempt.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to hold units in one conditional UPDATE and returns True if successful, False otherwise.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Holds stock for every line of an order using conditional updates or raises OutOfStock.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all held stock entries for a given order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Fix race condition during concurrent checkouts by using a single conditional database update, and release stock holds immediately when a payment fails or times out.
