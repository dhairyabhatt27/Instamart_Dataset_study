-- Orders per user distribution
SELECT 
    order_count_bucket,
    COUNT(*) as num_users,
    ROUND(CAST(COUNT(*) AS REAL) * 100.0 / SUM(COUNT(*)) OVER(), 2) as pct_users
FROM (
    SELECT 
        user_id,
        COUNT(*) as order_count,
        CASE 
            WHEN COUNT(*) = 1 THEN '1 order'
            WHEN COUNT(*) BETWEEN 2 AND 5 THEN '2-5 orders'
            WHEN COUNT(*) BETWEEN 6 AND 10 THEN '6-10 orders'
            WHEN COUNT(*) BETWEEN 11 AND 20 THEN '11-20 orders'
            ELSE '20+ orders'
        END as order_count_bucket
    FROM orders
    GROUP BY user_id
) user_orders
GROUP BY order_count_bucket
ORDER BY MIN(CASE 
    WHEN order_count_bucket = '1 order' THEN 1
    WHEN order_count_bucket = '2-5 orders' THEN 2
    WHEN order_count_bucket = '6-10 orders' THEN 3
    WHEN order_count_bucket = '11-20 orders' THEN 4
    ELSE 5
END);

-- order_count_bucket num_users pct_users
-- 2-5 orders	43576	21.13
-- 6-10 orders	60937	29.55
-- 11-20 orders	50965	24.72
-- 20+ orders	50731	24.6