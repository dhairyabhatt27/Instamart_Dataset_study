        WITH product_stats AS (
            SELECT 
                p.product_id,
                p.product_name,
                d.department,
                COUNT(*) as total_purchases,
                SUM(op.reordered) as repeat_purchases,
                AVG(op.reordered) as reorder_rate
            FROM products p
            JOIN order_products op ON p.product_id = op.product_id
            JOIN departments d ON p.department_id = d.department_id
            GROUP BY p.product_id, p.product_name, d.department
            HAVING total_purchases >= 100
        )
        SELECT 
            CASE 
                WHEN reorder_rate < 0.1 THEN 'One-Time (0-10%)'
                WHEN reorder_rate < 0.3 THEN 'Low Repeat (10-30%)'
                WHEN reorder_rate < 0.5 THEN 'Medium Repeat (30-50%)'
                WHEN reorder_rate < 0.7 THEN 'High Repeat (50-70%)'
                ELSE 'Staple Items (70%+)'
            END as product_type,
            COUNT(*) as product_count,
            ROUND(AVG(reorder_rate * 100), 1) as avg_reorder_rate_pct
        FROM product_stats
        GROUP BY product_type
        ORDER BY avg_reorder_rate_pct DESC