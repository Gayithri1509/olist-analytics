DROP TABLE IF EXISTS orders_clean;

CREATE TABLE orders_clean AS
SELECT
  order_id,
  customer_id,
  order_status,
  STR_TO_DATE(NULLIF(CAST(order_purchase_timestamp AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS purchase_ts,
  STR_TO_DATE(NULLIF(CAST(order_approved_at AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS approved_ts,
  STR_TO_DATE(NULLIF(CAST(order_delivered_carrier_date AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS carrier_ts,
  STR_TO_DATE(NULLIF(CAST(order_delivered_customer_date AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS delivered_ts,
  STR_TO_DATE(NULLIF(CAST(order_estimated_delivery_date AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS estimated_ts
FROM orders;

ALTER TABLE orders_clean
  ADD COLUMN delivery_days INT NULL,
  ADD COLUMN delay_days INT NULL,
  ADD COLUMN is_late TINYINT NULL,
  ADD COLUMN approval_to_carrier_days INT NULL,
  ADD COLUMN carrier_to_customer_days INT NULL;

UPDATE orders_clean SET
  delivery_days = DATEDIFF(delivered_ts, purchase_ts),
  delay_days = DATEDIFF(delivered_ts, estimated_ts),
  is_late = CASE WHEN delivered_ts IS NULL THEN NULL
                 WHEN DATE(delivered_ts) > DATE(estimated_ts) THEN 1 ELSE 0 END,
  approval_to_carrier_days = DATEDIFF(carrier_ts, approved_ts),
  carrier_to_customer_days = DATEDIFF(delivered_ts, carrier_ts);

ALTER TABLE orders_clean ADD PRIMARY KEY (order_id);

DROP TABLE IF EXISTS order_reviews_clean;

CREATE TABLE order_reviews_clean AS
SELECT review_id, order_id, review_score, review_comment_title, review_comment_message,
       review_creation_ts, review_answer_ts
FROM (
  SELECT review_id, order_id, review_score, review_comment_title, review_comment_message,
    STR_TO_DATE(NULLIF(CAST(review_creation_date AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS review_creation_ts,
    STR_TO_DATE(NULLIF(CAST(review_answer_timestamp AS CHAR),''),'%Y-%m-%d %H:%i:%s') AS review_answer_ts,
    ROW_NUMBER() OVER (
      PARTITION BY order_id
      ORDER BY STR_TO_DATE(NULLIF(CAST(review_answer_timestamp AS CHAR),''),'%Y-%m-%d %H:%i:%s') DESC, review_id
    ) AS rn
  FROM order_reviews
) x
WHERE rn = 1;

DROP TABLE IF EXISTS products_clean;

CREATE TABLE products_clean AS
SELECT p.*,
  COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category_english
FROM products p
LEFT JOIN product_category_name_translation t
  ON t.product_category_name = p.product_category_name;

DROP TABLE IF EXISTS geolocation_clean;

CREATE TABLE geolocation_clean AS
SELECT geolocation_zip_code_prefix AS zip_prefix,
  AVG(geolocation_lat) AS lat,
  AVG(geolocation_lng) AS lng,
  MIN(geolocation_state) AS state,
  COUNT(*) AS raw_rows
FROM geolocation
GROUP BY geolocation_zip_code_prefix