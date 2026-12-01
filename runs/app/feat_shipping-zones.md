# feat(shipping): introduce region-based shipping zones using PIN codes

This branch replaces the flat-rate shipping system with a zonal pricing model based on India Post PIN code regions. Shipping rates now vary by region (south ₹39, north/west ₹59, east ₹69, northeast/APS ₹99), while orders of ₹999 or more continue to ship free and carts without a PIN code display a standard quote of ₹49.

## Changes
- Added zone-based shipping rate calculation depending on the first digit or prefix of the destination PIN code.
- Updated shipping rates: south (₹39), north and west (₹59), east (₹69), and northeast and Army Postal Service (₹99).
- Maintained free shipping for orders of ₹999 or more across all zones.
- Configured the cart to quote the standard ₹49 flat rate before a PIN code is provided at checkout.
- Added unit tests covering zonal shipping rates, free shipping thresholds, and pre-checkout cart quotes.

## Functions
- `shoplite/services/shipping.py::zone_for_pincode` (implemented): Determines the shipping zone for a given PIN code by checking northeastern prefixes first, then falling back to the region indicated by the first digit.
- `shoplite/services/shipping.py::shipping_rate_for` (implemented): Calculates the shipping charge for an order based on its total amount and destination PIN code, applying free shipping, a flat quote if no PIN code is given, or the appropriate zone rate.

## Could not determine
- Nothing.

## Release note
Shipping is priced by zone from the PIN code's first digit: south ₹39, north and west ₹59, east ₹69, northeast and Army Postal Service ₹99. Orders of ₹999 or more still ship free. The cart shows ₹49 until a pincode is given at checkout.
