# refactor(reports): split reports service into a package by area

Refactored the monolithic reports service into a package with separate modules for sales and stock reports. Re-exported sales and stock report functions at the reports package level to maintain backwards compatibility.

## Changes
- Split shoplite/services/reports.py into the shoplite/services/reports package.
- Moved sales reports (sales_summary, top_products) into shoplite/services/reports/sales.py.
- Moved stock reports (low_stock) into shoplite/services/reports/stock.py.
- Created shoplite/services/reports/__init__.py to re-export reports functions.

## Functions
- `shoplite/services/reports/sales.py::sales_summary` (implemented): Calculates orders, revenue, discounts, and average order value between two dates using a SQL query and returns the result as a dictionary.
- `shoplite/services/reports/sales.py::top_products` (implemented): Retrieves the best-selling products by units sold between two dates up to a given limit.
- `shoplite/services/reports/stock.py::low_stock` (file does not parse): Active products with sellable stock at or below the threshold.

## Could not determine
- shoplite/services/reports/stock.py
- shoplite/services/reports/stock.py does not parse, so its functions could not be read

## Release note
No user-visible change.
