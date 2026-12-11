        SELECT 
            d.department_id,
            d.department,
            COUNT(DISTINCT p.product_id) as total_products,
            COUNT(DISTINCT op.order_id) as total_orders,
            COUNT(*) as total_items_sold,
            COUNT(DISTINCT o.user_id) as unique_customers,
            ROUND(AVG(op.reordered) * 100, 1) as avg_reorder_rate_pct,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as pct_of_total_items
        FROM departments d
        JOIN products p ON d.department_id = p.department_id
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        GROUP BY d.department_id, d.department
        ORDER BY total_items_sold DESC