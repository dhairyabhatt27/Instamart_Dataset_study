-- Check for nulls in orders table
SELECT 
    'orders' as table_name,
    SUM(CASE WHEN order_id IS NULL THEN 1 ELSE 0 END) as null_order_id,
    SUM(CASE WHEN user_id IS NULL THEN 1 ELSE 0 END) as null_user_id,
    SUM(CASE WHEN order_dow IS NULL THEN 1 ELSE 0 END) as null_dow,
    SUM(CASE WHEN order_hour_of_day IS NULL THEN 1 ELSE 0 END) as null_hour,
    SUM(CASE WHEN days_since_prior_order IS NULL THEN 1 ELSE 0 END) as null_days_since,
    CAST(SUM(CASE WHEN days_since_prior_order IS NULL THEN 1 ELSE 0 END) AS REAL) * 100 / COUNT(*) as pct_null_days_since
FROM orders;

-- table_name	orders
-- null_order_id	0
-- null_user_id	0
-- null_dow	0
-- null_hour	0
-- null_days_since	206209
-- pct_null_days_since	6.02759418581777




-- Check for orphaned records
SELECT 
    COUNT(DISTINCT op.order_id) as orders_in_products,
    COUNT(DISTINCT o.order_id) as orders_in_orders_table,
    COUNT(DISTINCT op.order_id) - COUNT(DISTINCT o.order_id) as orphaned_orders
FROM order_products op
LEFT JOIN orders o ON op.order_id = o.order_id;

-- orders_in_products	3346083
-- orders_in_orders_table	3346083
-- orphaned_orders	0
--what are orphaned records?
-- Check product references
SELECT 
    COUNT(DISTINCT op.product_id) as products_in_orders,
    COUNT(DISTINCT p.product_id) as products_in_products_table
FROM order_products op
LEFT JOIN products p ON op.product_id = p.product_id;

-- products_in_orders	49685
-- products_in_products_table	49685