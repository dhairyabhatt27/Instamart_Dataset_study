"""
PHASE 3: PRODUCT & REORDER ANALYSIS
Exports product-level CSVs. The queries themselves are in sql/.
"""

from analysis_utils import run_exports

EXPORTS = [
    ("top50_products.sql", "top_50_products.csv", "1. Top 50 most ordered products"),
    ("department_performance.sql", "department_performance.csv", "2. Department performance"),
    ("top20_aisles.sql", "top_20_aisles.csv", "3. Top 20 aisles by volume"),
    ("products_with_highest_reorder_rate.sql", "highest_reorder_products.csv", "4. Highest reorder-rate products"),
    ("reorder_rate_by_department.sql", "reorder_by_department.csv", "5. Reorder rate by department"),
    ("product_diversity_by_customer.sql", "product_diversity.csv", "6. Product diversity by customer"),
    ("purchase_patterns.sql", "product_purchase_patterns.csv", "7. Product purchase patterns"),
]

if __name__ == "__main__":
    run_exports("PHASE 3: PRODUCT & REORDER ANALYSIS", "phase3_products", EXPORTS)
