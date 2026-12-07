-- Q16 Business question: how concentrated is seller revenue in the top sellers?
SELECT COUNT(*) AS sellers,
       ROUND(SUM(items_revenue), 0) AS total_items_revenue,
       ROUND(100 * SUM(CASE WHEN rk <= 10 THEN items_revenue END) / SUM(items_revenue), 2) AS top10_share_pct,
       ROUND(100 * SUM(CASE WHEN rk <= 100 THEN items_revenue END) / SUM(items_revenue), 2) AS top100_share_pct
FROM (
  SELECT items_revenue, ROW_NUMBER() OVER (ORDER BY items_revenue DESC) AS rk
  FROM v_seller_performance
) x;

-- Q17 Business question: which established sellers (50 or more orders) have the worst reviews?
SELECT seller_id, seller_state, orders, items_revenue, avg_review, late_pct, avg_dispatch_days
FROM v_seller_performance
WHERE orders >= 50
ORDER BY avg_review ASC
LIMIT 10;

-- Q18 Business question: does slow seller dispatch lead to late delivery and worse reviews?
SELECT CASE WHEN approval_to_carrier_days <= 1 THEN '1 within 1 day'
            WHEN approval_to_carrier_days <= 3 THEN '2 within 2-3 days'
            WHEN approval_to_carrier_days <= 7 THEN '3 within 4-7 days'
            ELSE '4 more than 7 days' END AS dispatch_bucket,
       COUNT(*) AS orders,
       ROUND(100 * AVG(is_late), 2) AS late_pct,
       ROUND(AVG(review_score), 2) AS avg_review
FROM v_orders_enriched
WHERE delivered_ts IS NOT NULL AND approval_to_carrier_days IS NOT NULL
GROUP BY dispatch_bucket
ORDER BY dispatch_bucket;

-- Q19 Business question: in which categories do customers buy the same product again? (customer bought the same product in 2 or more orders)
SELECT category_english,
       COUNT(*) AS repeat_customer_product_pairs,
       COUNT(DISTINCT customer_unique_id) AS customers
FROM (
  SELECT c.customer_unique_id, i.product_id, p.category_english
  FROM order_items i
  JOIN orders_clean o ON o.order_id = i.order_id
  JOIN customers c ON c.customer_id = o.customer_id
  JOIN products_clean p ON p.product_id = i.product_id
  WHERE o.order_status NOT IN ('canceled','unavailable')
  GROUP BY c.customer_unique_id, i.product_id, p.category_english
  HAVING COUNT(DISTINCT i.order_id) > 1
) x
GROUP BY category_english
ORDER BY repeat_customer_product_pairs DESC
LIMIT 10;

-- Q20 Business question: how do customers pay and how many installments do they use?
SELECT pay.payment_type,
       COUNT(DISTINCT pay.order_id) AS orders,
       ROUND(SUM(CAST(pay.payment_value AS DECIMAL(12,2))), 0) AS payment_value,
       ROUND(AVG(CAST(pay.payment_installments AS UNSIGNED)), 2) AS avg_installments
FROM order_payments pay
JOIN orders_clean o ON o.order_id = pay.order_id
WHERE o.order_status NOT IN ('canceled','unavailable')
GROUP BY pay.payment_type
ORDER BY payment_value DESC;