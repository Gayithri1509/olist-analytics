DROP VIEW IF EXISTS v_seller_performance;

CREATE VIEW v_seller_performance AS
SELECT
  so.seller_id,
  s.seller_state,
  COUNT(*) AS orders,
  ROUND(SUM(so.revenue), 2) AS items_revenue,
  ROUND(AVG(r.review_score), 2) AS avg_review,
  ROUND(100 * AVG(o.is_late), 2) AS late_pct,
  ROUND(AVG(o.approval_to_carrier_days), 2) AS avg_dispatch_days
FROM (
  SELECT seller_id, order_id, SUM(CAST(price AS DECIMAL(12,2))) AS revenue
  FROM order_items
  GROUP BY seller_id, order_id
) so
JOIN sellers s ON s.seller_id = so.seller_id
JOIN orders_clean o ON o.order_id = so.order_id
LEFT JOIN order_reviews_clean r ON r.order_id = so.order_id
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY so.seller_id, s.seller_state