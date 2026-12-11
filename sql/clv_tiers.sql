        WITH basket_stats AS (
            SELECT 
                order_id,
                COUNT(*) as basket_size,
                AVG(reordered) as reordered
            FROM order_products
            GROUP BY order_id
        ),
        clv_data AS (
            SELECT 
                o.user_id,
                COUNT(DISTINCT o.order_id) as lifetime_orders,
                SUM(bs.basket_size) as total_items_lifetime,
                ROUND(
                    COUNT(DISTINCT o.order_id) * AVG(bs.basket_size) * (1 + AVG(bs.reordered)), 
                    2
                ) as clv_score
            FROM orders o
            LEFT JOIN basket_stats bs ON o.order_id = bs.order_id
            GROUP BY o.user_id
            HAVING lifetime_orders > 0
        ),
        clv_ranked AS (
            SELECT 
                user_id,
                lifetime_orders,
                total_items_lifetime,
                clv_score,
                NTILE(100) OVER (ORDER BY clv_score) as percentile
            FROM clv_data
        ),
        clv_tiers AS (
            SELECT 
                user_id,
                lifetime_orders,
                total_items_lifetime,
                clv_score,
                -- NTILE(100) returns 1..100, so "> 90" is the top 10 buckets (top 10%).
                -- ">= 90" would take 11 buckets (11%) and shift every tier boundary.
                CASE
                    WHEN percentile > 90 THEN 'Platinum'   -- top 10%
                    WHEN percentile > 75 THEN 'Gold'       -- next 15%
                    WHEN percentile > 50 THEN 'Silver'     -- next 25%
                    ELSE 'Bronze'                          -- bottom 50%
                END as clv_tier
            FROM clv_ranked
        )
        SELECT 
            clv_tier,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            ROUND(AVG(lifetime_orders), 1) as avg_lifetime_orders,
            ROUND(AVG(total_items_lifetime), 0) as avg_lifetime_items,
            ROUND(AVG(clv_score), 1) as avg_clv_score,
            ROUND(MIN(clv_score), 1) as min_clv_score,
            ROUND(MAX(clv_score), 1) as max_clv_score,
            SUM(total_items_lifetime) as total_items_from_tier,
            ROUND(SUM(total_items_lifetime) * 100.0 / SUM(SUM(total_items_lifetime)) OVER (), 1) as pct_of_total_volume
        FROM clv_tiers
        GROUP BY clv_tier
        ORDER BY 
            CASE clv_tier
                WHEN 'Platinum' THEN 1
                WHEN 'Gold' THEN 2
                WHEN 'Silver' THEN 3
                WHEN 'Bronze' THEN 4
            END