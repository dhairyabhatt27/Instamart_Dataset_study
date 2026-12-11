-- Average items per order
SELECT 
    ROUND(AVG(items_per_order), 2) as avg_items,
    MIN(items_per_order) as min_items,
    MAX(items_per_order) as max_items
FROM (
    SELECT 
        order_id,
        COUNT(*) as items_per_order
    FROM order_products
    GROUP BY order_id
) AS order_summary;  -- Added alias here!

-- avg_items	10.11
-- min_items	1
-- max_items	145

-- Distribution of order sizes
SELECT 
    CASE 
        WHEN items_per_order BETWEEN 1 AND 5 THEN '1-5 items'
        WHEN items_per_order BETWEEN 6 AND 10 THEN '6-10 items'
        WHEN items_per_order BETWEEN 11 AND 20 THEN '11-20 items'
        WHEN items_per_order BETWEEN 21 AND 30 THEN '21-30 items'
        ELSE '30+ items'
    END as order_size,
    COUNT(*) as num_orders,
    ROUND(CAST(COUNT(*) AS REAL) * 100.0 / SUM(COUNT(*)) OVER(), 2) as pct_orders
FROM (
    SELECT order_id, COUNT(*) as items_per_order
    FROM order_products
    GROUP BY order_id
) order_counts
GROUP BY order_size
ORDER BY MIN(items_per_order);

-- item bucket num_orders pct_users
-- 1-5 items	1040538	31.1
-- 6-10 items	1039954	31.08
-- 11-20 items	947742	28.32
-- 21-30 items	248821	7.44
-- 30+ items	69028	2.06