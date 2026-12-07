-- Q21 Business question: which categories (500+ reviewed orders) have the worst reviews, and are they also late more often?
SELECT oc.category_english,
       COUNT(*) AS orders,
       ROUND(AVG(o.review_score), 2) AS avg_review,
       ROUND(100 * AVG(o.review_score <= 2), 2) AS low_review_pct,
       ROUND(100 * AVG(o.is_late), 2) AS late_pct
FROM (
  SELECT DISTINCT i.order_id, p.category_english
  FROM order_items i
  JOIN products_clean p ON p.product_id = i.product_id
) oc
JOIN v_orders_enriched o ON o.order_id = oc.order_id
WHERE o.order_status NOT IN ('canceled','unavailable') AND o.review_score IS NOT NULL
GROUP BY oc.category_english
HAVING COUNT(*) >= 500
ORDER BY avg_review ASC
LIMIT 10;

-- Q22 Business question: how does the lost order rate (definition A: canceled + unavailable) change by month?
SELECT DATE_FORMAT(purchase_ts, '%Y-%m') AS month,
       COUNT(*) AS orders,
       SUM(order_status IN ('canceled','unavailable')) AS lost_orders,
       ROUND(100 * AVG(order_status IN ('canceled','unavailable')), 2) AS lost_pct
FROM orders_clean
GROUP BY DATE_FORMAT(purchase_ts, '%Y-%m')
HAVING COUNT(*) >= 1000
ORDER BY month;

-- Q23 Business question: which states (1000+ orders) have the highest lost order rate?
SELECT c.customer_state,
       COUNT(*) AS orders,
       SUM(o.order_status IN ('canceled','unavailable')) AS lost_orders,
       ROUND(100 * AVG(o.order_status IN ('canceled','unavailable')), 2) AS lost_pct
FROM orders_clean o
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY c.customer_state
HAVING COUNT(*) >= 1000
ORDER BY lost_pct DESC
LIMIT 10;

-- Q24 Business question: which categories carry the heaviest freight cost relative to item price?
SELECT p.category_english,
       COUNT(*) AS items,
       ROUND(SUM(CAST(i.price AS DECIMAL(12,2))), 0) AS items_revenue,
       ROUND(SUM(CAST(i.freight_value AS DECIMAL(12,2))), 0) AS freight,
       ROUND(100 * SUM(CAST(i.freight_value AS DECIMAL(12,2))) / SUM(CAST(i.price AS DECIMAL(12,2))), 1) AS freight_pct_of_price
FROM order_items i
JOIN orders_clean o ON o.order_id = i.order_id
JOIN products_clean p ON p.product_id = i.product_id
WHERE o.order_status NOT IN ('canceled','unavailable')
GROUP BY p.category_english
HAVING COUNT(*) >= 1000
ORDER BY freight_pct_of_price DESC
LIMIT 10;

-- Q25 Business question: how many reviews include a written comment, by score?
SELECT review_score,
       COUNT(*) AS reviews,
       SUM(NULLIF(TRIM(review_comment_message), '') IS NOT NULL) AS with_comment,
       ROUND(100 * AVG(NULLIF(TRIM(review_comment_message), '') IS NOT NULL), 2) AS pct_with_comment
FROM order_reviews_clean
GROUP BY review_score
ORDER BY review_score;