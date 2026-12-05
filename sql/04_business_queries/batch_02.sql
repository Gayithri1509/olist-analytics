-- Q6 Business question: is delivery performance or customer satisfaction getting worse over time?
SELECT DATE_FORMAT(purchase_ts, '%Y-%m') AS month,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
       ROUND(100 * AVG(is_late), 2) AS late_pct,
       ROUND(AVG(review_score), 2) AS avg_review,
       ROUND(100 * AVG(review_score <= 2), 2) AS low_review_pct
FROM v_orders_enriched
WHERE delivered_ts IS NOT NULL
GROUP BY DATE_FORMAT(purchase_ts, '%Y-%m')
HAVING COUNT(*) >= 100
ORDER BY month;

-- Q7 Business question: how do review scores differ between late and on-time orders?
SELECT is_late,
       review_score,
       COUNT(*) AS orders,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY is_late), 2) AS pct_within_group
FROM v_orders_enriched
WHERE is_late IS NOT NULL AND review_score IS NOT NULL
GROUP BY is_late, review_score
ORDER BY is_late, review_score;

-- Q8 Business question: does a longer delay mean a worse review?
SELECT CASE WHEN delay_days <= 0 THEN '1 on time or early'
            WHEN delay_days <= 3 THEN '2 late 1-3 days'
            WHEN delay_days <= 7 THEN '3 late 4-7 days'
            WHEN delay_days <= 14 THEN '4 late 8-14 days'
            ELSE '5 late 15+ days' END AS delay_bucket,
       COUNT(*) AS orders,
       ROUND(AVG(review_score), 2) AS avg_review,
       ROUND(100 * AVG(review_score <= 2), 2) AS low_review_pct
FROM v_orders_enriched
WHERE delivered_ts IS NOT NULL AND review_score IS NOT NULL
GROUP BY delay_bucket
ORDER BY delay_bucket;

-- Q9 Business question: is the delay on the seller side or the courier side?
SELECT is_late,
       COUNT(*) AS orders,
       ROUND(AVG(approval_to_carrier_days), 2) AS avg_seller_dispatch_days,
       ROUND(AVG(carrier_to_customer_days), 2) AS avg_courier_transit_days,
       ROUND(AVG(delivery_days), 2) AS avg_total_delivery_days
FROM v_orders_enriched
WHERE is_late IS NOT NULL
GROUP BY is_late
ORDER BY is_late;

-- Q10 Business question: which states have the worst lateness, and how long is the promised vs actual delivery?
SELECT customer_state,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(delivery_days), 1) AS avg_actual_days,
       ROUND(AVG(DATEDIFF(estimated_ts, purchase_ts)), 1) AS avg_promised_days,
       ROUND(100 * AVG(is_late), 2) AS late_pct,
       ROUND(AVG(review_score), 2) AS avg_review
FROM v_orders_enriched
WHERE delivered_ts IS NOT NULL
GROUP BY customer_state
HAVING COUNT(*) >= 500
ORDER BY late_pct DESC
LIMIT 10;