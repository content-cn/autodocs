# feat(shipping): introduce zone-based shipping rates

This branch implements zone-based shipping rates determined by the customer's PIN code. The warehouse location in Bengaluru provides cheaper shipping to the southern region, while orders of ₹999 or more remain free across all zones and carts without an address default to the standard flat rate.

## Changes
- Added zone mapping and rates based on PIN code first digit and northeast prefixes.
- Updated shipping rate calculation to use zone-specific pricing when a pincode is provided, falling back to flat rate before checkout.
- Preserved free shipping for orders of ₹999 or more regardless of destination zone.
- Updated existing tests and added comprehensive coverage for zone-based shipping rates and cart quotes.

## Functions
- `shoplite/services/shipping.py::zone_for_pincode` (implemented): Returns the shipping zone for a given PIN code by checking northeast prefixes first and then mapping the first digit.
- `shoplite/services/shipping.py::shipping_rate_for` (implemented): Calculates the shipping charge based on order amount and PIN code, offering free shipping above a threshold, flat rate when no PIN code is supplied, and zone rates otherwise.

## Could not determine
- Nothing.

## Release note
Shipping is now priced by zone based on the PIN code's first digit (south ₹39, north/west ₹59, east ₹69, northeast/Army Postal Service ₹99). Orders of ₹999 or more ship free, and carts show ₹49 until a pincode is provided.
