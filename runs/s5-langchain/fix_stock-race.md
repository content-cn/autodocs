# fix(stock): prevent race conditions and release holds on failed payments

This branch fixes stock race conditions by performing reservation checks and updates in a single conditional SQL update statement. It also ensures that failed or errored payments immediately release their stock holds rather than waiting for expiration.

## Changes
- Replaced read-then-write stock checks with a single conditional UPDATE statement in try_reserve to prevent race conditions.
- Added release_order_holds to immediately release stock holds on failed payments and gateway errors.
- Updated test suites to verify immediate stock release on failed payments and gateway errors, as well as concurrency expectations.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Releases order stock holds, marks the order as failed, and saves the payment attempt.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to hold inventory units in one conditional UPDATE and returns whether it succeeded.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Reserves stock for each line item in an order or raises OutOfStock.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all held stock entries associated with an order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Holds are now taken in one conditional UPDATE to prevent race conditions, and failed or timed-out payments immediately release their stock holds.
