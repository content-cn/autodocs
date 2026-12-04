# fix(stock): prevent race conditions and release holds immediately on failed payments

This branch fixes stock race conditions by performing stock reservations within a single conditional UPDATE statement. It also ensures that failed or timed-out payments immediately release their stock holds rather than waiting for the 15-minute expiration window.

## Changes
- Replaced separate read-then-write stock reservation checks with a single conditional UPDATE (`try_reserve`) to prevent concurrent checkout races for the last item.
- Added `release_order_holds` to release an order's reserved stock immediately upon failed payment execution.
- Updated existing tests and added new test coverage for immediate hold releases on failed payments and gateway errors.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Mark the order failed and save the payment attempt.
- `shoplite/services/stock.py::try_reserve` (implemented): Hold units in one conditional UPDATE; False if there is not enough stock.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Hold stock for every line of an order, or raise OutOfStock.
- `shoplite/services/stock.py::release_order_holds` (implemented): Give back all of an order's held stock (skipped under the leak fault).

## Could not determine
- Nothing.

## Release note
Fixed stock race conditions and released failed-payment holds immediately.
