DROP VIEW IF EXISTS v_customer_summary;

CREATE VIEW v_customer_summary AS
SELECT
  customer_unique_id,
  MIN(customer_state) AS customer_state,
  COUNT(*) AS orders,
  MIN(purchase_ts) AS first_purchase,
  MAX(purchase_ts) AS last_purchase,
  SUM(payment_value) AS total_spent,
  ROUND(AVG(review_score), 2) AS avg_review,
  SUM(is_late = 1) AS late_orders
FROM v_orders_enriched
WHERE order_status NOT IN ('canceled', 'unavailable')
GROUP BY customer_unique_id