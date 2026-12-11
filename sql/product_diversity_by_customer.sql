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