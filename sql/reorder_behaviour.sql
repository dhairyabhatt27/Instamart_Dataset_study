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