# fix(stock): prevent race conditions and release holds immediately on failed payments

This branch resolves stock race conditions during concurrent checkouts by using a single conditional UPDATE statement for reservations. It also ensures that failed or declined payments immediately release their stock holds rather than waiting for TTL expiration.

## Changes
- Replaced read-then-write reservation logic with a single atomic conditional UPDATE via try_reserve in shoplite/services/stock.py.
- Added release_order_holds in shoplite/services/stock.py to immediately release stock holds when an order fails.
- Updated record_failed_payment to call stock.release_order_holds immediately upon payment failure.
- Updated and added tests for immediate stock release on failed payments and gateway errors.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Marks the order as failed, releases its stock holds, and records the failed payment attempt.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to hold inventory units in one conditional UPDATE and returns True if successful, False otherwise.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Reserves stock for each line item of an order using try_reserve and raises OutOfStock if unsuccessful.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all held stock entries for a given order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Failed or timed-out payments now release stock holds immediately instead of waiting for 15-minute expiration, and concurrent checkouts are safely handled via atomic updates.
