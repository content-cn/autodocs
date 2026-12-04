# refactor(services): split reports service into submodules

Refactored the monolithic reports service into a package with dedicated modules for sales and stock reports.

## Changes
- Split shoplite/services/reports.py into shoplite/services/reports/sales.py and shoplite/services/reports/stock.py.
- Added shoplite/services/reports/__init__.py to re-export report functions.

## Functions
- `shoplite/services/reports/sales.py::sales_summary` (implemented): Calculates orders, revenue, discounts, and average order value between two dates using a SQL query.
- `shoplite/services/reports/sales.py::top_products` (implemented): Retrieves best-selling products by units between two dates using a SQL query.
- `shoplite/services/reports/stock.py::low_stock` (file does not parse): Active products with sellable stock at or below the threshold.

## Could not determine
- shoplite/services/reports/stock.py
- shoplite/services/reports/stock.py does not parse, so its functions could not be read

## Release note
Refactored reports service into sales and stock submodules.
