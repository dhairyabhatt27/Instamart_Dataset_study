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