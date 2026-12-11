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
        LIMIT 50;