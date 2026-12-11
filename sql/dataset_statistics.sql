-- Basic dataset statistics
SELECT 
    'orders' as table_name,
    COUNT(*) as total_rows,
    COUNT(DISTINCT user_id) as unique_users,
    COUNT(DISTINCT order_id) as unique_orders,
    MIN(order_number) as min_order_num,
    MAX(order_number) as max_order_num
FROM orders;

-- table_name	orders
-- total_rows	3421083
-- unique_users	206209
-- unique_orders	3421083
-- min_order_num	1
-- max_order_num	100

-- Product statistics
SELECT 
    COUNT(*) as total_products,
    COUNT(DISTINCT department_id) as unique_departments,
    COUNT(DISTINCT aisle_id) as unique_aisles
FROM products;

-- total_products	49688
-- unique_departments	21
-- unique_aisles	134

-- Order-product relationship
SELECT 
    COUNT(*) as total_order_items,
    COUNT(DISTINCT order_id) as orders_with_products,
    COUNT(DISTINCT product_id) as products_ordered
FROM order_products;

-- total_order_items	33819106
-- orders_with_products	3346083
-- products_ordered	49685