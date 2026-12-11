"""
PHASE 3: PRODUCT & REORDER ANALYSIS
All SQL queries - Python just exports results
"""

import sqlite3
import csv
import os
from datetime import datetime

DATABASE_NAME = 'instacart.db'
OUTPUT_FOLDER = 'phase3_products'


def create_output_folder():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)


def export_query(conn, query, filename, description):
    print(f"\n{'='*70}")
    print(f"{description}")
    print(f"{'='*70}")
    
    try:
        cursor = conn.cursor()
        print("Executing SQL query...")
        cursor.execute(query)
        
        columns = [desc[0] for desc in cursor.description]
        results = cursor.fetchall()
        
        filepath = os.path.join(OUTPUT_FOLDER, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(results)
        
        print(f"✓ Exported {len(results)} rows to: {filename}")
        
        if len(results) > 0 and len(results) <= 20:
            print(f"\nPreview:")
            print("  " + " | ".join(columns))
            for row in results[:5]:
                print("  " + " | ".join(str(x)[:15] for x in row))
        
        return True
        
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False


def main():
    print("\n" + "="*70)
    print("PHASE 3: PRODUCT & REORDER ANALYSIS")
    print("="*70)
    
    create_output_folder()
    conn = sqlite3.connect(DATABASE_NAME)
    
    # =====================================================
    # QUERY 1: Top 50 Products Overall
    # =====================================================
    
    export_query(conn, """
        SELECT 
            p.product_id,
            p.product_name,
            a.aisle,
            d.department,
            COUNT(DISTINCT op.order_id) as times_ordered,
            COUNT(DISTINCT o.user_id) as unique_customers,
            ROUND(AVG(op.reordered) * 100, 1) as reorder_rate_pct,
            ROUND(AVG(op.add_to_cart_order), 1) as avg_cart_position
        FROM products p
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        JOIN aisles a ON p.aisle_id = a.aisle_id
        JOIN departments d ON p.department_id = d.department_id
        GROUP BY p.product_id, p.product_name, a.aisle, d.department
        ORDER BY times_ordered DESC
        LIMIT 50
    """, 'top_50_products.csv', 'Query 1: Top 50 Most Ordered Products')
    
    # =====================================================
    # QUERY 2: Department Performance Summary
    # =====================================================
    
    export_query(conn, """
        SELECT 
            d.department_id,
            d.department,
            COUNT(DISTINCT p.product_id) as total_products,
            COUNT(DISTINCT op.order_id) as total_orders,
            COUNT(*) as total_items_sold,
            COUNT(DISTINCT o.user_id) as unique_customers,
            ROUND(AVG(op.reordered) * 100, 1) as avg_reorder_rate_pct,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as pct_of_total_items
        FROM departments d
        JOIN products p ON d.department_id = p.department_id
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        GROUP BY d.department_id, d.department
        ORDER BY total_items_sold DESC
    """, 'department_performance.csv', 'Query 2: Department Performance Summary')
    
    # =====================================================
    # QUERY 3: Top 20 Aisles by Sales Volume
    # =====================================================
    
    export_query(conn, """
        SELECT 
            a.aisle_id,
            a.aisle,
            d.department,
            COUNT(DISTINCT p.product_id) as total_products,
            COUNT(*) as total_items_sold,
            COUNT(DISTINCT o.user_id) as unique_customers,
            ROUND(AVG(op.reordered) * 100, 1) as avg_reorder_rate_pct,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as pct_of_total_items
        FROM aisles a
        JOIN products p ON a.aisle_id = p.aisle_id
        JOIN departments d ON p.department_id = d.department_id
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        GROUP BY a.aisle_id, a.aisle, d.department
        ORDER BY total_items_sold DESC
        LIMIT 20
    """, 'top_20_aisles.csv', 'Query 3: Top 20 Aisles by Volume')
    
    # =====================================================
    # QUERY 4: Products with Highest Reorder Rates
    # =====================================================
    
    export_query(conn, """
        SELECT 
            p.product_id,
            p.product_name,
            a.aisle,
            d.department,
            COUNT(*) as total_orders,
            SUM(op.reordered) as reorder_count,
            ROUND(AVG(op.reordered) * 100, 1) as reorder_rate_pct,
            COUNT(DISTINCT o.user_id) as unique_customers
        FROM products p
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        JOIN aisles a ON p.aisle_id = a.aisle_id
        JOIN departments d ON p.department_id = d.department_id
        GROUP BY p.product_id, p.product_name, a.aisle, d.department
        HAVING total_orders >= 1000
        ORDER BY reorder_rate_pct DESC
        LIMIT 50
    """, 'highest_reorder_products.csv', 'Query 4: Products with Highest Reorder Rates')
    
    # =====================================================
    # QUERY 5: Reorder Rate by Department
    # =====================================================
    
    export_query(conn, """
        SELECT 
            d.department,
            COUNT(*) as total_items,
            SUM(op.reordered) as reordered_items,
            COUNT(*) - SUM(op.reordered) as first_time_items,
            ROUND(AVG(op.reordered) * 100, 1) as reorder_rate_pct
        FROM departments d
        JOIN products p ON d.department_id = p.department_id
        JOIN order_products op ON p.product_id = op.product_id
        GROUP BY d.department
        ORDER BY reorder_rate_pct DESC
    """, 'reorder_by_department.csv', 'Query 5: Reorder Rates by Department')
    
    # =====================================================
    # QUERY 6: Product Diversity by Customer Segment
    # =====================================================
    
    export_query(conn, """
        WITH user_product_counts AS (
            SELECT 
                o.user_id,
                COUNT(DISTINCT op.product_id) as unique_products,
                COUNT(*) as total_items
            FROM orders o
            JOIN order_products op ON o.order_id = op.order_id
            GROUP BY o.user_id
        )
        SELECT 
            CASE 
                WHEN unique_products <= 10 THEN '1-10 products'
                WHEN unique_products <= 25 THEN '11-25 products'
                WHEN unique_products <= 50 THEN '26-50 products'
                WHEN unique_products <= 100 THEN '51-100 products'
                ELSE '100+ products'
            END as product_diversity,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(unique_products), 1) as avg_unique_products,
            ROUND(AVG(total_items), 1) as avg_total_items
        FROM user_product_counts
        GROUP BY product_diversity
        ORDER BY 
            CASE 
                WHEN unique_products <= 10 THEN 1
                WHEN unique_products <= 25 THEN 2
                WHEN unique_products <= 50 THEN 3
                WHEN unique_products <= 100 THEN 4
                ELSE 5
            END
    """, 'product_diversity.csv', 'Query 6: Product Diversity by Customer')
    
    # =====================================================
    # QUERY 7: One-Time vs Repeat Purchase Products
    # =====================================================
    
    export_query(conn, """
        WITH product_stats AS (
            SELECT 
                p.product_id,
                p.product_name,
                d.department,
                COUNT(*) as total_purchases,
                SUM(op.reordered) as repeat_purchases,
                AVG(op.reordered) as reorder_rate
            FROM products p
            JOIN order_products op ON p.product_id = op.product_id
            JOIN departments d ON p.department_id = d.department_id
            GROUP BY p.product_id, p.product_name, d.department
            HAVING total_purchases >= 100
        )
        SELECT 
            CASE 
                WHEN reorder_rate < 0.1 THEN 'One-Time (0-10%)'
                WHEN reorder_rate < 0.3 THEN 'Low Repeat (10-30%)'
                WHEN reorder_rate < 0.5 THEN 'Medium Repeat (30-50%)'
                WHEN reorder_rate < 0.7 THEN 'High Repeat (50-70%)'
                ELSE 'Staple Items (70%+)'
            END as product_type,
            COUNT(*) as product_count,
            ROUND(AVG(reorder_rate * 100), 1) as avg_reorder_rate_pct
        FROM product_stats
        GROUP BY product_type
        ORDER BY avg_reorder_rate_pct DESC
    """, 'product_purchase_patterns.csv', 'Query 7: Product Purchase Pattern Distribution')
    
    conn.close()
    
    print("\n" + "="*70)
    print("✅ PHASE 3 COMPLETE!")
    print("="*70)
    print(f"Results saved to: {os.path.abspath(OUTPUT_FOLDER)}/")
    print("\nExported files:")
    print("  1. top_50_products.csv")
    print("  2. department_performance.csv")
    print("  3. top_20_aisles.csv")
    print("  4. highest_reorder_products.csv")
    print("  5. reorder_by_department.csv")
    print("  6. product_diversity.csv")
    print("  7. product_purchase_patterns.csv")
    print("="*70)


if __name__ == "__main__":
    main()