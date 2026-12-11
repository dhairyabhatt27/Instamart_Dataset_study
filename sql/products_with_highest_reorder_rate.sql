        SELECT 
            p.product_id,
            p.product_name,
            a.aisle,
            d.department,
            COUNT(*) as total_orders,
            SUM(op.reordered) as reorder_count,
            ROUND(AVG(op.reordered) * 100, 1) as reorder_rate_pct,
            COUNT(DISTINCT o.user_id) as unique_customers
        FROM products p
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        JOIN aisles a ON p.aisle_id = a.aisle_id
        JOIN departments d ON p.department_id = d.department_id
        GROUP BY p.product_id, p.product_name, a.aisle, d.department
        HAVING total_orders >= 1000
        -- sort on the unrounded rate so ties at 1 decimal are ordered correctly
        ORDER BY AVG(op.reordered) DESC, total_orders DESC
        LIMIT 50;