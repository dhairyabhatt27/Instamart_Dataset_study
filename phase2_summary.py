"""
PHASE 2: RFM & CLV ANALYSIS - SUMMARY INSIGHTS
Exports aggregated, analysis-ready CSVs for visualization.
The queries themselves are in sql/.
"""

from analysis_utils import run_exports

EXPORTS = [
    ("rfm_segment_summary.sql", "rfm_segment_summary.csv", "1. RFM segment distribution"),
    ("segment_value_comparison.sql", "segment_value_comparison.csv", "2. Segment value comparison"),
    ("clv_tiers.sql", "clv_tier_distribution.csv", "3. Customer lifetime value tiers"),
    ("recency_distribution.sql", "recency_distribution.csv", "4. Recency distribution"),
    ("frequency_distribution.sql", "frequency_distribution.csv", "5. Order frequency distribution"),
    ("basket_size_distribution.sql", "basket_size_distribution.csv", "6. Basket size distribution"),
    ("reorder_behaviour.sql", "reorder_behavior_summary.csv", "7. Reorder behavior summary"),
]

if __name__ == "__main__":
    run_exports("PHASE 2: SUMMARY ANALYSIS", "phase2_summary", EXPORTS)
