-- Q1 Business question: how do orders and net revenue trend month by month?
SELECT DATE_FORMAT(purchase_ts, '%Y-%m') AS month,
       COUNT(*) AS orders,
       ROUND(SUM(CASE WHEN order_status NOT IN ('canceled','unavailable') THEN payment_value END), 0) AS net_revenue
FROM v_orders_enriched
GROUP BY DATE_FORMAT(purchase_ts, '%Y-%m')
ORDER BY month;

-- Q2 Business question: how are orders and money split by order status?
SELECT order_status,
       COUNT(*) AS orders,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_orders,
       ROUND(SUM(payment_value), 0) AS payment_value
FROM v_orders_enriched
GROUP BY order_status
ORDER BY orders DESC;

-- Q3 Business question: which states bring the most revenue and how do they perform?
SELECT customer_state,
       COUNT(*) AS orders,
       ROUND(SUM(payment_value), 0) AS net_revenue,
       ROUND(AVG(payment_value), 2) AS avg_order_value,
       ROUND(AVG(review_score), 2) AS avg_review,
       ROUND(100 * AVG(is_late), 2) AS late_pct
FROM v_orders_enriched
WHERE order_status NOT IN ('canceled','unavailable')
GROUP BY customer_state
ORDER BY net_revenue DESC
LIMIT 10;

-- Q4 Business question: is revenue concentrated in a few customers? what is the average spend per customer?
SELECT COUNT(*) AS customers,
       ROUND(SUM(total_spent), 0) AS total_revenue,
       ROUND(AVG(total_spent), 2) AS avg_spend_per_customer,
       ROUND(MAX(total_spent), 2) AS top_customer_spend,
       ROUND(100 * MAX(total_spent) / SUM(total_spent), 4) AS top_customer_share_pct
FROM v_customer_summary;

-- Q5 Business question: which product categories earn the most? (avg_review is per item row, approximate)
SELECT p.category_english,
       COUNT(DISTINCT i.order_id) AS orders,
       ROUND(SUM(CAST(i.price AS DECIMAL(12,2))), 0) AS items_revenue,
       ROUND(AVG(r.review_score), 2) AS avg_review
FROM order_items i
JOIN orders_clean o ON o.order_id = i.order_id
JOIN products_clean p ON p.product_id = i.product_id
LEFT JOIN order_reviews_clean r ON r.order_id = i.order_id
WHERE o.order_status NOT IN ('canceled','unavailable')
GROUP BY p.category_english
ORDER BY items_revenue DESC
LIMIT 10;