        SELECT 
            a.aisle_id,
            a.aisle,
            d.department,
            COUNT(DISTINCT p.product_id) as total_products,
            COUNT(*) as total_items_sold,
            COUNT(DISTINCT o.user_id) as unique_customers,
            ROUND(AVG(op.reordered) * 100, 1) as avg_reorder_rate_pct,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as pct_of_total_items
        FROM aisles a
        JOIN products p ON a.aisle_id = p.aisle_id
        JOIN departments d ON p.department_id = d.department_id
        JOIN order_products op ON p.product_id = op.product_id
        JOIN orders o ON op.order_id = o.order_id
        GROUP BY a.aisle_id, a.aisle, d.department
        ORDER BY total_items_sold DESC
        LIMIT 20;