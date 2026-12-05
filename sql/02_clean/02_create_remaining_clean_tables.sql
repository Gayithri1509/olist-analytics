DROP TABLE IF EXISTS order_reviews_clean;

CREATE TABLE order_reviews_clean AS
SELECT review_id, order_id, review_score, review_comment_title, review_comment_message,
       review_creation_ts, review_answer_ts
FROM (
  SELECT review_id, order_id, review_score, review_comment_title, review_comment_message,
    STR_TO_DATE(NULLIF(NULLIF(CAST(review_creation_date AS CHAR),''),'0000-00-00 00:00:00'),'%Y-%m-%d %H:%i:%s') AS review_creation_ts,
    STR_TO_DATE(NULLIF(NULLIF(CAST(review_answer_timestamp AS CHAR),''),'0000-00-00 00:00:00'),'%Y-%m-%d %H:%i:%s') AS review_answer_ts,
    ROW_NUMBER() OVER (
      PARTITION BY order_id
      ORDER BY STR_TO_DATE(NULLIF(NULLIF(CAST(review_answer_timestamp AS CHAR),''),'0000-00-00 00:00:00'),'%Y-%m-%d %H:%i:%s') DESC, review_id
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