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