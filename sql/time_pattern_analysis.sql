-- Orders by hour of day
SELECT 
    order_hour_of_day,
    COUNT(*) as order_count,
    ROUND(CAST(COUNT(*) AS REAL) * 100.0 / SUM(COUNT(*)) OVER(), 2) as pct_orders
FROM orders
GROUP BY order_hour_of_day
ORDER BY order_hour_of_day;


-- order_hour_of_day order_count pct_orders
-- 0	22758	0.67
-- 1	12398	0.36
-- 2	7539	0.22
-- 3	5474	0.16
-- 4	5527	0.16
-- 5	9569	0.28
-- 6	30529	0.89
-- 7	91868	2.69
-- 8	178201	5.21
-- 9	257812	7.54
-- 10	288418	8.43
-- 11	284728	8.32
-- 12	272841	7.98
-- 13	277999	8.13
-- 14	283042	8.27
-- 15	283639	8.29
-- 16	272553	7.97
-- 17	228795	6.69
-- 18	182912	5.35
-- 19	140569	4.11
-- 20	104292	3.05
-- 21	78109	2.28
-- 22	61468	1.8
-- 23	40043	1.17
-- Orders by day of week
SELECT 
    order_dow,
    CASE order_dow
        WHEN 0 THEN 'Sunday'
        WHEN 1 THEN 'Monday'
        WHEN 2 THEN 'Tuesday'
        WHEN 3 THEN 'Wednesday'
        WHEN 4 THEN 'Thursday'
        WHEN 5 THEN 'Friday'
        WHEN 6 THEN 'Saturday'
    END as day_name,
    COUNT(*) as order_count,
    ROUND(CAST(COUNT(*) AS REAL) * 100.0 / SUM(COUNT(*)) OVER(), 2) as pct_orders
FROM orders
GROUP BY order_dow
ORDER BY order_dow;

-- order_dow day_name order_count pct_orders
-- 0	Sunday	600905	17.56
-- 1	Monday	587478	17.17
-- 2	Tuesday	467260	13.66
-- 3	Wednesday	436972	12.77
-- 4	Thursday	426339	12.46
-- 5	Friday	453368	13.25
-- 6	Saturday	448761	13.12