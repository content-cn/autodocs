# fix(stock): prevent stock race condition and release failed payment holds immediately

This branch prevents concurrency race conditions during stock reservation by combining the inventory check and update into a single conditional database query. It also updates failed and gateway-error payment flows to release reserved stock immediately rather than waiting for reservation expiration.

## Changes
- Replaced separate stock check and increment steps with a single conditional UPDATE statement in try_reserve to safely handle concurrent checkouts.
- Added release_order_holds to release stock holds immediately when a payment fails or encounters a gateway error.
- Updated tests to verify immediate stock release on failed or erroneous payments and adjusted test metrics expectations accordingly.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Releases order holds, marks the order as payment failed, records the payment attempt, and updates related metrics.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to reserve stock units in a single conditional update statement, returning True if successful or False if insufficient stock exists.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Reserves stock for each item in an order using try_reserve and creates reservation ledger entries, raising OutOfStock if reservation fails.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all held stock reservation entries for a given order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Fixed stock race conditions by performing reservations in a single conditional update, and release failed payment stock holds immediately.
