# feat(shipping): introduce region-based shipping zones

This branch implements zone-based shipping calculations derived from Indian PIN codes. The cart quotes a flat ₹49 standard rate before a PIN code is provided, while checkout charges region-specific rates ranging from ₹39 to ₹99, keeping orders of ₹999 or more free across all zones.

## Changes
- Added shipping zone mappings based on PIN code prefixes and first digits.
- Updated shipping_rate_for to accept an optional pincode and look up zone-specific rates.
- Maintained free shipping for orders of ₹999 or more regardless of destination zone.
- Ensured cart quotes the default flat rate of ₹49 when no PIN code is supplied.

## Functions
- `shoplite/services/shipping.py::zone_for_pincode` (implemented): Determines the shipping zone for a given PIN code by checking northeast prefixes first and falling back to the first-digit India Post region mapping.
- `shoplite/services/shipping.py::shipping_rate_for` (implemented): Calculates the shipping charge for an order value, returning zero for orders over ₹999, the default flat rate if no PIN code is provided, or the specific zone rate otherwise.

## Could not determine
- Nothing.

## Release note
Shipping is priced by zone from the PIN code's first digit: south ₹39, north and west ₹59, east ₹69, northeast and Army Postal Service ₹99. Orders of ₹999 or more still ship free. The cart shows ₹49 until a pincode is given at checkout.
