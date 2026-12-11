        SELECT 
            d.department,
            COUNT(*) as total_items,
            SUM(op.reordered) as reordered_items,
            COUNT(*) - SUM(op.reordered) as first_time_items,
            ROUND(AVG(op.reordered) * 100, 1) as reorder_rate_pct
        FROM departments d
        JOIN products p ON d.department_id = p.department_id
        JOIN order_products op ON p.product_id = op.product_id
        GROUP BY d.department
        ORDER BY reorder_rate_pct DESC