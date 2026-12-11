       WITH user_last_order AS (
            SELECT user_id, MAX(order_number) as max_order_num
            FROM orders
            GROUP BY user_id
        ),
        user_recency AS (
            SELECT o.user_id, o.days_since_prior_order as recency_days
            FROM orders o
            INNER JOIN user_last_order ulo 
                ON o.user_id = ulo.user_id AND o.order_number = ulo.max_order_num
        ),
        basket_sizes AS (
            SELECT order_id, COUNT(*) as basket_size
            FROM order_products
            GROUP BY order_id
        ),
        rfm_base AS (
            SELECT 
                o.user_id,
                ur.recency_days,
                COUNT(DISTINCT o.order_id) as frequency,
                AVG(bs.basket_size) as avg_basket_size
            FROM orders o
            LEFT JOIN user_recency ur ON o.user_id = ur.user_id
            LEFT JOIN basket_sizes bs ON o.order_id = bs.order_id
            GROUP BY o.user_id, ur.recency_days
        ),
        rfm_scores AS (
            SELECT 
                user_id,
                recency_days,
                frequency,
                avg_basket_size,
                -- days_since_prior_order is capped at 30, so "<= 30" never let
                -- anyone reach score 1. 30 now means "30+ days" -> score 1.
                CASE
                    WHEN recency_days <= 7 THEN 5
                    WHEN recency_days <= 14 THEN 4
                    WHEN recency_days <= 21 THEN 3
                    WHEN recency_days < 30 THEN 2
                    ELSE 1
                END as r_score,
                NTILE(5) OVER (ORDER BY frequency) as f_score,
                NTILE(5) OVER (ORDER BY avg_basket_size) as m_score
            FROM rfm_base
            WHERE recency_days IS NOT NULL
        ),
        segments AS (
            SELECT 
                CASE 
                    WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
                    WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
                    WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
                    WHEN r_score <= 2 AND f_score >= 4 THEN 'At Risk'
                    WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
                    WHEN r_score >= 3 AND f_score <= 2 THEN 'Promising'
                    ELSE 'Needs Attention'
                END as segment,
                user_id,
                recency_days,
                frequency,
                avg_basket_size,
                r_score,
                f_score,
                m_score
            FROM rfm_scores
        )
        SELECT 
            segment,
            COUNT(*) as customer_count,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) as percentage,
            -- gap between the customer's last two orders (no real dates exist)
            ROUND(AVG(recency_days), 1) as avg_last_order_gap_days,
            ROUND(AVG(frequency), 1) as avg_total_orders,
            ROUND(AVG(avg_basket_size), 1) as avg_items_per_order,
            ROUND(AVG(r_score), 1) as avg_recency_score,
            ROUND(AVG(f_score), 1) as avg_frequency_score,
            ROUND(AVG(m_score), 1) as avg_basket_score
        FROM segments
        GROUP BY segment
        ORDER BY customer_count DESC