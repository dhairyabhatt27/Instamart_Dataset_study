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