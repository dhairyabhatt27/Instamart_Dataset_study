"""
PHASE 2: RFM & CLV ANALYSIS - SUMMARY INSIGHTS
Exports aggregated, analysis-ready data for visualization
"""

import sqlite3
import csv
import os
from datetime import datetime

DATABASE_NAME = 'instacart.db'
OUTPUT_FOLDER = 'phase2_summary'


def create_output_folder():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"✓ Created folder: {OUTPUT_FOLDER}/")


def export_query(conn, query, filename, description):
    print(f"\n{'='*70}")
    print(f"{description}")
    print(f"{'='*70}")
    
    try:
        cursor = conn.cursor()
        print("Executing query...")
        cursor.execute(query)
        
        columns = [desc[0] for desc in cursor.description]
        results = cursor.fetchall()
        
        filepath = os.path.join(OUTPUT_FOLDER, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(results)
        
        print(f"✓ Exported {len(results)} rows to: {filename}")
        
        # Preview first few rows
        if len(results) > 0:
            print(f"\nPreview of results:")
            print("  " + " | ".join(columns))
            print("  " + "-" * 60)
            for row in results[:5]:
                print("  " + " | ".join(str(x) for x in row))
        
        return True
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False


def main():
    print("\n" + "="*70)
    print("PHASE 2: SUMMARY ANALYSIS (READY FOR VISUALIZATION)")
    print("="*70)
    
    create_output_folder()
    
    print(f"\nConnecting to: {DATABASE_NAME}")
    conn = sqlite3.connect(DATABASE_NAME)
    print("✓ Connected")
    
    # =====================================================
    # SUMMARY 1: RFM Segment Distribution
    # =====================================================
    # Shows: % of customers in each segment, their behavior
    # USE FOR: Pie charts, bar charts showing segment sizes
    
    print("\n" + "="*70)
    print("QUERY 1: RFM SEGMENT DISTRIBUTION")
    print("="*70)
    print("This shows the percentage of customers in each segment")
    print("(Champions, Loyal, At Risk, etc.) with their avg behavior")
    
    export_query(conn, """
        WITH user_last_order AS (
            SELECT user_id, MAX(order_number) as max_order_num
            FROM orders
            GROUP BY user_id
        ),
        user_recency AS (
            SELECT o.user_id, o.days_since_prior_order as recency_days
            FROM orders o
            INNER JOIN user_last_order ulo 
                ON o.user_id = ulo.user_id AND o.order_number = ulo.max_order_num
        ),
        basket_sizes AS (
            SELECT order_id, COUNT(*) as basket_size
            FROM order_products
            GROUP BY order_id
        ),
        rfm_base AS (
            SELECT 
                o.user_id,
                MAX(o.order_number) as total_orders,
                ur.recency_days,
                COUNT(DISTINCT o.order_id) as frequency,
                AVG(bs.basket_size) as avg_basket_size
            FROM orders o
            LEFT JOIN user_recency ur ON o.user_id = ur.user_id
            LEFT JOIN basket_sizes bs ON o.order_id = bs.order_id
            GROUP BY o.user_id, ur.recency_days
        ),
        rfm_scores AS (
            SELECT 
                user_id,
                recency_days,
                frequency,
                avg_basket_size,
                CASE 
                    WHEN recency_days <= 7 THEN 5
                    WHEN recency_days <= 14 THEN 4
                    WHEN recency_days <= 21 THEN 3
                    WHEN recency_days <= 30 THEN 2
                    ELSE 1
                END as r_score,
                NTILE(5) OVER (ORDER BY frequency) as f_score,
                NTILE(5) OVER (ORDER BY avg_basket_size) as m_score
            FROM rfm_base
            WHERE recency_days IS NOT NULL
        ),
        segments AS (
            SELECT 
                CASE 
                    WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
                    WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
                    WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
                    WHEN r_score <= 2 AND f_score >= 4 THEN 'At Risk'
                    WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
                    WHEN r_score >= 3 AND f_score <= 2 THEN 'Promising'
                    ELSE 'Needs Attention'
                END as segment,
                user_id,
                recency_days,
                frequency,
                avg_basket_size,
                r_score,
                f_score,
                m_score
            FROM rfm_scores
        )
        SELECT 
            segment,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(recency_days), 1) as avg_days_since_last_order,
            ROUND(AVG(frequency), 1) as avg_total_orders,
            ROUND(AVG(avg_basket_size), 1) as avg_items_per_order,
            ROUND(AVG(r_score), 1) as avg_recency_score,
            ROUND(AVG(f_score), 1) as avg_frequency_score,
            ROUND(AVG(m_score), 1) as avg_basket_score
        FROM segments
        GROUP BY segment
        ORDER BY customer_count DESC
    """, 'rfm_segment_summary.csv', 'RFM Segment Distribution')
    
    # =====================================================
    # SUMMARY 2: Segment Comparison Matrix
    # =====================================================
    # Deep comparison of segments side-by-side
    # USE FOR: Heatmaps, comparison tables
    
    print("\n" + "="*70)
    print("QUERY 2: SEGMENT VALUE COMPARISON")
    print("="*70)
    print("Compares total revenue potential across segments")
    
    export_query(conn, """
        WITH user_last_order AS (
            SELECT user_id, MAX(order_number) as max_order_num
            FROM orders
            GROUP BY user_id
        ),
        user_recency AS (
            SELECT o.user_id, o.days_since_prior_order as recency_days
            FROM orders o
            INNER JOIN user_last_order ulo 
                ON o.user_id = ulo.user_id AND o.order_number = ulo.max_order_num
        ),
        basket_sizes AS (
            SELECT order_id, COUNT(*) as basket_size
            FROM order_products
            GROUP BY order_id
        ),
        rfm_base AS (
            SELECT 
                o.user_id,
                ur.recency_days,
                COUNT(DISTINCT o.order_id) as frequency,
                SUM(bs.basket_size) as total_items,
                AVG(bs.basket_size) as avg_basket_size
            FROM orders o
            LEFT JOIN user_recency ur ON o.user_id = ur.user_id
            LEFT JOIN basket_sizes bs ON o.order_id = bs.order_id
            GROUP BY o.user_id, ur.recency_days
        ),
        rfm_scores AS (
            SELECT 
                user_id,
                recency_days,
                frequency,
                total_items,
                avg_basket_size,
                CASE 
                    WHEN recency_days <= 7 THEN 5
                    WHEN recency_days <= 14 THEN 4
                    WHEN recency_days <= 21 THEN 3
                    WHEN recency_days <= 30 THEN 2
                    ELSE 1
                END as r_score,
                NTILE(5) OVER (ORDER BY frequency) as f_score,
                NTILE(5) OVER (ORDER BY avg_basket_size) as m_score
            FROM rfm_base
            WHERE recency_days IS NOT NULL
        ),
        segments AS (
            SELECT 
                CASE 
                    WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
                    WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
                    WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
                    WHEN r_score <= 2 AND f_score >= 4 THEN 'At Risk'
                    WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
                    WHEN r_score >= 3 AND f_score <= 2 THEN 'Promising'
                    ELSE 'Needs Attention'
                END as segment,
                total_items
            FROM rfm_scores
        )
        SELECT 
            segment,
            COUNT(*) as customer_count,
            SUM(total_items) as total_items_purchased,
            ROUND(AVG(total_items), 0) as avg_items_per_customer,
            ROUND(SUM(total_items) * 100.0 / SUM(SUM(total_items)) OVER (), 1) as pct_of_total_volume,
            -- Value score: combines count and spending
            ROUND(COUNT(*) * AVG(total_items), 0) as segment_value_score
        FROM segments
        GROUP BY segment
        ORDER BY segment_value_score DESC
    """, 'segment_value_comparison.csv', 'Segment Value Comparison')
    
    # =====================================================
    # SUMMARY 3: CLV Tier Distribution
    # =====================================================
    # Customer value tiers (Platinum, Gold, Silver, Bronze)
    # USE FOR: Understanding customer value distribution
    
    print("\n" + "="*70)
    print("QUERY 3: CUSTOMER LIFETIME VALUE TIERS")
    print("="*70)
    print("Shows distribution of customers by value tier")
    
    export_query(conn, """
        WITH basket_stats AS (
            SELECT 
                order_id,
                COUNT(*) as basket_size,
                AVG(reordered) as reordered
            FROM order_products
            GROUP BY order_id
        ),
        clv_data AS (
            SELECT 
                o.user_id,
                COUNT(DISTINCT o.order_id) as lifetime_orders,
                SUM(bs.basket_size) as total_items_lifetime,
                ROUND(
                    COUNT(DISTINCT o.order_id) * AVG(bs.basket_size) * (1 + AVG(bs.reordered)), 
                    2
                ) as clv_score
            FROM orders o
            LEFT JOIN basket_stats bs ON o.order_id = bs.order_id
            GROUP BY o.user_id
            HAVING lifetime_orders > 0
        ),
        clv_ranked AS (
            SELECT 
                user_id,
                lifetime_orders,
                total_items_lifetime,
                clv_score,
                NTILE(100) OVER (ORDER BY clv_score) as percentile
            FROM clv_data
        ),
        clv_tiers AS (
            SELECT 
                user_id,
                lifetime_orders,
                total_items_lifetime,
                clv_score,
                CASE 
                    WHEN percentile >= 90 THEN 'Platinum'
                    WHEN percentile >= 75 THEN 'Gold'
                    WHEN percentile >= 50 THEN 'Silver'
                    ELSE 'Bronze'
                END as clv_tier
            FROM clv_ranked
        )
        SELECT 
            clv_tier,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(lifetime_orders), 1) as avg_lifetime_orders,
            ROUND(AVG(total_items_lifetime), 0) as avg_lifetime_items,
            ROUND(AVG(clv_score), 1) as avg_clv_score,
            ROUND(MIN(clv_score), 1) as min_clv_score,
            ROUND(MAX(clv_score), 1) as max_clv_score,
            SUM(total_items_lifetime) as total_items_from_tier,
            ROUND(SUM(total_items_lifetime) * 100.0 / SUM(SUM(total_items_lifetime)) OVER (), 1) as pct_of_total_volume
        FROM clv_tiers
        GROUP BY clv_tier
        ORDER BY 
            CASE clv_tier
                WHEN 'Platinum' THEN 1
                WHEN 'Gold' THEN 2
                WHEN 'Silver' THEN 3
                WHEN 'Bronze' THEN 4
            END
    """, 'clv_tier_distribution.csv', 'CLV Tier Distribution')
    
    # =====================================================
    # SUMMARY 4: Recency Distribution
    # =====================================================
    # How recently did customers order?
    # USE FOR: Identifying churn risk
    
    print("\n" + "="*70)
    print("QUERY 4: RECENCY DISTRIBUTION")
    print("="*70)
    print("Shows when customers last ordered (churn risk indicator)")
    
    export_query(conn, """
        WITH user_last_order AS (
            SELECT user_id, MAX(order_number) as max_order_num
            FROM orders
            GROUP BY user_id
        ),
        user_recency AS (
            SELECT 
                o.user_id,
                o.days_since_prior_order as recency_days
            FROM orders o
            INNER JOIN user_last_order ulo 
                ON o.user_id = ulo.user_id AND o.order_number = ulo.max_order_num
        )
        SELECT 
            CASE 
                WHEN recency_days <= 7 THEN '0-7 days (Very Recent)'
                WHEN recency_days <= 14 THEN '8-14 days (Recent)'
                WHEN recency_days <= 21 THEN '15-21 days (Moderate)'
                WHEN recency_days <= 30 THEN '22-30 days (At Risk)'
                ELSE '30+ days (High Risk)'
            END as recency_bucket,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage
        FROM user_recency
        WHERE recency_days IS NOT NULL
        GROUP BY recency_bucket
        ORDER BY 
            CASE 
                WHEN recency_days <= 7 THEN 1
                WHEN recency_days <= 14 THEN 2
                WHEN recency_days <= 21 THEN 3
                WHEN recency_days <= 30 THEN 4
                ELSE 5
            END
    """, 'recency_distribution.csv', 'Customer Recency Distribution')
    
    # =====================================================
    # SUMMARY 5: Frequency Distribution
    # =====================================================
    # How often do customers order?
    # USE FOR: Understanding customer engagement levels
    
    print("\n" + "="*70)
    print("QUERY 5: ORDER FREQUENCY DISTRIBUTION")
    print("="*70)
    print("Shows how many orders customers have placed")
    
    export_query(conn, """
        WITH user_orders AS (
            SELECT 
                user_id,
                COUNT(*) as order_count
            FROM orders
            GROUP BY user_id
        )
        SELECT 
            CASE 
                WHEN order_count = 1 THEN '1 order (One-time)'
                WHEN order_count BETWEEN 2 AND 5 THEN '2-5 orders (Low)'
                WHEN order_count BETWEEN 6 AND 10 THEN '6-10 orders (Medium)'
                WHEN order_count BETWEEN 11 AND 20 THEN '11-20 orders (High)'
                WHEN order_count BETWEEN 21 AND 50 THEN '21-50 orders (Very High)'
                ELSE '50+ orders (Super Users)'
            END as frequency_bucket,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(order_count), 1) as avg_orders_in_bucket
        FROM user_orders
        GROUP BY frequency_bucket
        ORDER BY 
            CASE 
                WHEN order_count = 1 THEN 1
                WHEN order_count BETWEEN 2 AND 5 THEN 2
                WHEN order_count BETWEEN 6 AND 10 THEN 3
                WHEN order_count BETWEEN 11 AND 20 THEN 4
                WHEN order_count BETWEEN 21 AND 50 THEN 5
                ELSE 6
            END
    """, 'frequency_distribution.csv', 'Order Frequency Distribution')
    
    # =====================================================
    # SUMMARY 6: Basket Size Distribution
    # =====================================================
    # How many items per order?
    # USE FOR: Understanding shopping behavior
    
    print("\n" + "="*70)
    print("QUERY 6: BASKET SIZE DISTRIBUTION")
    print("="*70)
    print("Shows typical number of items per order")
    
    export_query(conn, """
        WITH basket_sizes AS (
            SELECT 
                order_id,
                COUNT(*) as items_in_basket
            FROM order_products
            GROUP BY order_id
        )
        SELECT 
            CASE 
                WHEN items_in_basket <= 5 THEN '1-5 items (Small)'
                WHEN items_in_basket <= 10 THEN '6-10 items (Medium)'
                WHEN items_in_basket <= 20 THEN '11-20 items (Large)'
                WHEN items_in_basket <= 30 THEN '21-30 items (Very Large)'
                ELSE '30+ items (Bulk)'
            END as basket_size_bucket,
            COUNT(*) as order_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(items_in_basket), 1) as avg_items_in_bucket
        FROM basket_sizes
        GROUP BY basket_size_bucket
        ORDER BY 
            CASE 
                WHEN items_in_basket <= 5 THEN 1
                WHEN items_in_basket <= 10 THEN 2
                WHEN items_in_basket <= 20 THEN 3
                WHEN items_in_basket <= 30 THEN 4
                ELSE 5
            END
    """, 'basket_size_distribution.csv', 'Basket Size Distribution')
    
    # =====================================================
    # SUMMARY 7: Reorder Behavior Summary
    # =====================================================
    # Overall reorder patterns
    # USE FOR: Understanding customer loyalty
    
    print("\n" + "="*70)
    print("QUERY 7: REORDER BEHAVIOR SUMMARY")
    print("="*70)
    print("Shows overall reorder vs first-time purchase patterns")
    
    export_query(conn, """
        WITH user_reorder_stats AS (
            SELECT 
                o.user_id,
                COUNT(*) as total_items,
                SUM(op.reordered) as reordered_items,
                ROUND(AVG(op.reordered) * 100, 1) as reorder_rate
            FROM orders o
            JOIN order_products op ON o.order_id = op.order_id
            GROUP BY o.user_id
        )
        SELECT 
            CASE 
                WHEN reorder_rate = 0 THEN '0% (All New Items)'
                WHEN reorder_rate <= 20 THEN '1-20% (Explorers)'
                WHEN reorder_rate <= 40 THEN '21-40% (Mixed)'
                WHEN reorder_rate <= 60 THEN '41-60% (Loyal)'
                WHEN reorder_rate <= 80 THEN '61-80% (Very Loyal)'
                ELSE '81-100% (Repeat Buyers)'
            END as reorder_behavior,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(reorder_rate), 1) as avg_reorder_rate,
            ROUND(AVG(total_items), 0) as avg_total_items
        FROM user_reorder_stats
        GROUP BY reorder_behavior
        ORDER BY 
            CASE 
                WHEN reorder_rate = 0 THEN 1
                WHEN reorder_rate <= 20 THEN 2
                WHEN reorder_rate <= 40 THEN 3
                WHEN reorder_rate <= 60 THEN 4
                WHEN reorder_rate <= 80 THEN 5
                ELSE 6
            END
    """, 'reorder_behavior_summary.csv', 'Reorder Behavior Summary')
    
    conn.close()
    
    print("\n" + "="*70)
    print("✅ PHASE 2 COMPLETE!")
    print("="*70)
    print(f"\nAll summaries saved to: {os.path.abspath(OUTPUT_FOLDER)}/")
    print("\nYou now have 7 analysis-ready CSV files:")
    print("  1. rfm_segment_summary.csv - Segment distribution & metrics")
    print("  2. segment_value_comparison.csv - Which segments drive value")
    print("  3. clv_tier_distribution.csv - Customer value tiers")
    print("  4. recency_distribution.csv - When customers last ordered")
    print("  5. frequency_distribution.csv - Order frequency patterns")
    print("  6. basket_size_distribution.csv - Typical order sizes")
    print("  7. reorder_behavior_summary.csv - Loyalty patterns")
    print("\n💡 These can be directly imported into Excel, Tableau, or Python")
    print("   for visualization without any additional processing!")
    print("="*70)


if __name__ == "__main__":
    main()