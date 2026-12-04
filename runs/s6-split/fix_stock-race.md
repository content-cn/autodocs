# fix(stock): reserve stock conditionally and release holds on failed payment

Fixes race conditions during simultaneous checkouts by using a single conditional database UPDATE for stock reservation. Also releases stock holds immediately when a payment attempt fails or times out, rather than waiting for reservation expiration.

## Changes
- Reserve stock in a single conditional UPDATE query to prevent race conditions during concurrent checkouts.
- Release held stock immediately when an order payment fails or times out.
- Add helper functions `try_reserve` and `release_order_holds` to manage reservation attempts and releases.

## Functions
- `shoplite/services/checkout.py::record_failed_payment` (implemented): Releases order stock holds, marks the order payment as failed, and records the payment attempt.
- `shoplite/services/stock.py::try_reserve` (implemented): Attempts to hold the requested quantity of inventory for a product using a single conditional update statement, returning True if successful.
- `shoplite/services/stock.py::reserve_for_order` (implemented): Holds stock for every line of an order using conditional reservation or raises OutOfStock if insufficient inventory is available.
- `shoplite/services/stock.py::release_order_holds` (implemented): Releases all held stock entries for an order unless the reservation leak fault is enabled.

## Could not determine
- Nothing.

## Release note
Fixed race condition during concurrent checkouts and ensure failed payments release held stock immediately.
