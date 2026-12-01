# fix(stock): prevent race conditions and release holds on failed payments

This branch fixes a stock race condition by replacing separate read-and-write checks with a conditional update statement. It also ensures that failed or errored payments immediately release their stock holds instead of waiting for the reservation TTL to expire.

## Changes
- Replaced separate inventory read and write operations with a conditional UPDATE statement in try_reserve to safely handle concurrent checkouts.
- Added release_order_holds in shoplite/services/stock.py and invoked it from record_failed_payment so failed or errored payments immediately release reserved stock.
- Updated tests to verify immediate stock release on failed payments and gateway timeouts, and adjusted concurrency/metric tests.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Marks the order as payment failed, records the payment attempt, and immediately releases the order's stock holds.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to atomically hold units using a conditional UPDATE statement, returning True if successful and False otherwise.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Holds stock for every line of an order using try_reserve, raising OutOfStock if insufficient units are available.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all active reservation entries for an order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Failed or timed-out payments now release their stock holds immediately instead of waiting 15 minutes. Checkouts now handle concurrency safely via conditional updates.
