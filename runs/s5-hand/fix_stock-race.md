# fix(stock): prevent race conditions and release holds on failed payments

Fixes a stock race condition by using atomic conditional updates during reservation and ensures failed or declined payments immediately release their stock holds instead of waiting for expiration.

## Changes
- Replaced separate stock read-and-write checks with an atomic conditional UPDATE query in `try_reserve`.
- Updated `reserve_for_order` to invoke `try_reserve` and raise `OutOfStock` using `available_units` if reservation fails.
- Added `release_order_holds` to release all reservation entries associated with an order, and integrated it into `record_failed_payment`.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Releases order stock holds, marks the order status as failed, and saves the payment attempt record.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to hold units in a single conditional update, returning True on success and False if insufficient stock is available.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Holds stock for each order line using atomic conditional updates or raises OutOfStock.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all reservation entries for an order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Two checkouts at the same moment can no longer overdraw inventory because stock holds use an atomic UPDATE. Failed or timed-out payments now release their stock holds immediately.
