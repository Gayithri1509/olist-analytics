-- Q11 Business question: which states have the most high spenders? (ASSUMPTION: high spender = total spend of 500 BRL or more)
SELECT customer_state,
       COUNT(*) AS customers,
       SUM(total_spent >= 500) AS high_spenders,
       ROUND(100 * AVG(total_spent >= 500), 2) AS pct_high_spenders,
       ROUND(SUM(CASE WHEN total_spent >= 500 THEN total_spent END), 0) AS high_spender_revenue
FROM v_customer_summary
GROUP BY customer_state
HAVING COUNT(*) >= 500
ORDER BY pct_high_spenders DESC
LIMIT 10;

-- Q12 Business question: how many products never produced a net sale?
SELECT COUNT(*) AS products_total,
       SUM(sold.product_id IS NULL) AS products_no_net_sales
FROM products_clean p
LEFT JOIN (
  SELECT DISTINCT i.product_id
  FROM order_items i
  JOIN orders_clean o ON o.order_id = i.order_id
  WHERE o.order_status NOT IN ('canceled','unavailable')
) sold ON sold.product_id = p.product_id;

-- Q13 Business question: how many sellers never produced a net sale?
SELECT COUNT(*) AS sellers_total,
       SUM(sp.seller_id IS NULL) AS sellers_no_net_sales
FROM sellers s
LEFT JOIN v_seller_performance sp ON sp.seller_id = s.seller_id;

-- Q14 Business question: does cross-state shipping (seller state differs from customer state) mean slower delivery? (item level)
SELECT CASE WHEN s.seller_state = c.customer_state THEN 'same state' ELSE 'cross state' END AS route,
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
GROUP BY route;

-- Q15 Business question: which individual products earn the most?
SELECT i.product_id,
       p.category_english,
       COUNT(*) AS units_sold,
       ROUND(SUM(CAST(i.price AS DECIMAL(12,2))), 0) AS items_revenue
FROM order_items i
JOIN orders_clean o ON o.order_id = i.order_id
JOIN products_clean p ON p.product_id = i.product_id
WHERE o.order_status NOT IN ('canceled','unavailable')
GROUP BY i.product_id, p.category_english
ORDER BY items_revenue DESC
LIMIT 10;