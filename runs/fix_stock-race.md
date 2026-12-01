# fix(stock): prevent race conditions and release holds on failed payments

This branch replaces separate stock check and reserve operations with a single atomic conditional update, preventing race conditions when concurrent checkouts target the last items. It also updates failed payments to release stock holds immediately instead of waiting for the TTL expiration.

## Changes
- Replaced separate inventory check and reservation steps with a single conditional UPDATE via try_reserve in shoplite/services/stock.py.
- Added stock.release_order_holds to record_failed_payment so failed or errored payments immediately release their stock holds.
- Updated existing tests to reflect immediate hold release on failed payments and atomic stock reservation behavior.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Marks the order as payment failed, releases its stock holds, and records a failed payment attempt.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to hold units in one conditional UPDATE and returns True if successful, or False if there is not enough stock.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Holds stock for each order line using try_reserve, raising OutOfStock if reservation fails.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all held stock entries for a given order unless the reservation leak fault is active.

## Could not determine
- Nothing.

## Release note
Fix race conditions during checkout stock reservation and release stock holds immediately on failed payments.
