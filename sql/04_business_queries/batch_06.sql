-- Q26 Business question: do customers whose first order arrived late come back less often? (descriptive, window is short)
WITH ranked AS (
  SELECT customer_unique_id, is_late,
         ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY purchase_ts, order_id) AS rn,
         COUNT(*) OVER (PARTITION BY customer_unique_id) AS total_orders
  FROM v_orders_enriched
  WHERE order_status NOT IN ('canceled','unavailable')
)
SELECT CASE WHEN is_late = 1 THEN 'first order late'
            WHEN is_late = 0 THEN 'first order on time'
            ELSE 'first order not delivered' END AS first_order,
       COUNT(*) AS customers,
       SUM(total_orders > 1) AS repeat_customers,
       ROUND(100 * AVG(total_orders > 1), 2) AS repeat_pct
FROM ranked
WHERE rn = 1
GROUP BY first_order
ORDER BY first_order;

-- Q27 Business question: do customers with a bad first review come back less often?
WITH ranked AS (
  SELECT customer_unique_id, review_score,
         ROW_NUMBER() OVER (PARTITION BY customer_unique_id ORDER BY purchase_ts, order_id) AS rn,
         COUNT(*) OVER (PARTITION BY customer_unique_id) AS total_orders
  FROM v_orders_enriched
  WHERE order_status NOT IN ('canceled','unavailable')
)
SELECT review_score AS first_order_review,
       COUNT(*) AS customers,
       SUM(total_orders > 1) AS repeat_customers,
       ROUND(100 * AVG(total_orders > 1), 2) AS repeat_pct
FROM ranked
WHERE rn = 1 AND review_score IS NOT NULL
GROUP BY review_score
ORDER BY review_score;

-- Q28 Business question: which seller-state to customer-state routes (500+ items) are late most often?
SELECT s.seller_state, c.customer_state,
       COUNT(*) AS items,
       ROUND(AVG(o.delivery_days), 1) AS avg_delivery_days,
       ROUND(100 * AVG(o.is_late), 2) AS late_pct,
       ROUND(AVG(r.review_score), 2) AS avg_review
FROM order_items i
JOIN orders_clean o ON o.order_id = i.order_id
JOIN customers c ON c.customer_id = o.customer_id
JOIN sellers s ON s.seller_id = i.seller_id
LEFT JOIN order_reviews_clean r ON r.order_id = i.order_id
WHERE o.delivered_ts IS NOT NULL
GROUP BY s.seller_state, c.customer_state
HAVING COUNT(*) >= 500
ORDER BY late_pct DESC
LIMIT 10;

-- Q29 Business question: are orders with items from several sellers delivered later?
SELECT CASE WHEN x.n_sellers = 1 THEN '1 seller' ELSE '2+ sellers' END AS seller_mix,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(o.delivery_days), 1) AS avg_delivery_days,
       ROUND(100 * AVG(o.is_late), 2) AS late_pct,
       ROUND(AVG(o.review_score), 2) AS avg_review
FROM (
  SELECT order_id, COUNT(DISTINCT seller_id) AS n_sellers
  FROM order_items
  GROUP BY order_id
) x
JOIN v_orders_enriched o ON o.order_id = x.order_id
WHERE o.delivered_ts IS NOT NULL
GROUP BY seller_mix
ORDER BY seller_mix;

-- Q30 Business question: is lateness linked to how long the promised delivery window is?
SELECT CASE WHEN DATEDIFF(estimated_ts, purchase_ts) < 15 THEN '1 promised under 15 days'
            WHEN DATEDIFF(estimated_ts, purchase_ts) < 25 THEN '2 promised 15-24 days'
            WHEN DATEDIFF(estimated_ts, purchase_ts) < 35 THEN '3 promised 25-34 days'
            ELSE '4 promised 35+ days' END AS promise_bucket,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(delivery_days), 1) AS avg_actual_days,
       ROUND(100 * AVG(is_late), 2) AS late_pct,
       ROUND(AVG(review_score), 2) AS avg_review
FROM v_orders_enriched
WHERE delivered_ts IS NOT NULL
GROUP BY promise_bucket
ORDER BY promise_bucket;