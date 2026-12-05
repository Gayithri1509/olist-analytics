DROP VIEW IF EXISTS v_orders_enriched;

CREATE VIEW v_orders_enriched AS
SELECT
  o.order_id, o.customer_id, c.customer_unique_id, c.customer_state, c.customer_city,
  o.order_status, o.purchase_ts, o.approved_ts, o.carrier_ts, o.delivered_ts, o.estimated_ts,
  o.delivery_days, o.delay_days, o.is_late,
  o.approval_to_carrier_days, o.carrier_to_customer_days,
  COALESCE(i.items_count, 0) AS items_count,
  i.items_value, i.freight_value,
  p.payment_value,
  r.review_score
FROM orders_clean o
JOIN customers c ON c.customer_id = o.customer_id
LEFT JOIN (
  SELECT order_id, COUNT(*) AS items_count,
         SUM(CAST(price AS DECIMAL(12,2))) AS items_value,
         SUM(CAST(freight_value AS DECIMAL(12,2))) AS freight_value
  FROM order_items GROUP BY order_id
) i ON i.order_id = o.order_id
LEFT JOIN (
  SELECT order_id, SUM(CAST(payment_value AS DECIMAL(12,2))) AS payment_value
  FROM order_payments GROUP BY order_id
) p ON p.order_id = o.order_id
LEFT JOIN order_reviews_clean r ON r.order_id = o.order_id