# Data Dictionary

Schema: learn_olist. Currency: BRL.


## customers

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| CUSTOMER_ID | varchar(50) | NO | TODO |  |
| customer_unique_id | varchar(50) | YES | Real person ID. Use this to count customers | 96,096 distinct vs 99,441 customer_id |
| customer_zip_code | varchar(10) | YES | TODO |  |
| customer_city | varchar(50) | YES | Customer city |  |
| customer_state | varchar(5) | YES | Customer state (2-letter code, 27 states) |  |

## geolocation

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| geolocation_zip_code_prefix | varchar(10) | YES | First 5 digits of zip code (join key) | Many rows per zip; aggregate (avg lat/lng) before joining |
| geolocation_lat | float | YES | Latitude |  |
| geolocation_lng | float | YES | Longitude |  |
| geolocation_city | varchar(100) | YES | City name |  |
| geolocation_state | varchar(5) | YES | State code |  |

## order_items

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| order_id | varchar(50) | NO | Unique order ID |  |
| order_item_id | int | NO | Item number inside the order (1, 2, 3...) |  |
| product_id | varchar(50) | YES | Unique product ID |  |
| seller_id | varchar(50) | YES | Unique seller ID |  |
| shipping_limit_date | datetime | YES | Deadline for the seller to hand the item to the courier |  |
| price | decimal(10,2) | YES | Item price (BRL) |  |
| freight_value | decimal(10,2) | YES | Shipping cost for that item (BRL) |  |

## order_payments

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| order_id | varchar(50) | YES | Unique order ID |  |
| payment_sequential | int | YES | Payment number when an order is paid in several parts |  |
| payment_type | varchar(30) | YES | Method: credit_card, boleto, voucher, debit_card |  |
| payment_installments | int | YES | Number of installments chosen |  |
| payment_value | decimal(10,2) | YES | Amount of that payment row (BRL) | Orders can have several payment rows; SUM per order before joining |

## order_reviews

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| review_id | varchar(50) | YES | Review ID | Duplicates possible, check in DQ log |
| order_id | varchar(50) | YES | Unique order ID |  |
| review_score | int | YES | Customer rating, 1 (worst) to 5 (best) | Only customers who reviewed are visible (bias) |
| review_comment_title | varchar(255) | YES | Optional review title (Portuguese) |  |
| review_comment_message | text | YES | Optional review text (Portuguese) | Many NULLs; Portuguese text |
| review_creation_date | datetime | YES | Date the review survey was sent |  |
| review_answer_timestamp | datetime | YES | When the customer submitted the review |  |

## orders

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| order_id | varchar(50) | NO | Unique order ID |  |
| customer_id | varchar(50) | YES | Links the order to customers.customer_id (per-order key) |  |
| order_status | varchar(20) | YES | Order stage: delivered, shipped, canceled, unavailable, invoiced, processing, created, approved | Two 'lost order' definitions exist: always state which one you use |
| order_purchase_timestamp | datetime | YES | When the customer placed the order |  |
| order_approved_at | datetime | YES | When payment was approved | NULL has business meaning, never delete |
| order_delivered_carrier_date | datetime | YES | When the seller handed the order to the courier | NULL has business meaning, never delete |
| order_delivered_customer_date | datetime | YES | When the customer actually received it | NULL = not delivered / canceled, keep it |
| order_estimated_delivery_date | datetime | YES | Delivery date promised to the customer |  |

## product_category_name_translation

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| product_category_name | varchar(100) | YES | Category name in Portuguese (join key) | Some NULLs possible; translate via translation table |
| product_category_name_english | varchar(100) | YES | Category name in English |  |

## products

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| product_id | varchar(50) | NO | Unique product ID |  |
| product_category_name | varchar(100) | YES | Product category (Portuguese) | Some NULLs possible; translate via translation table |
| product_name_length | int | YES | TODO |  |
| product_description_length | int | YES | TODO |  |
| product_photos_qty | int | YES | Number of product photos |  |
| product_weight_g | int | YES | Product weight in grams |  |
| product_length_cm | int | YES | Package length in cm |  |
| product_height_cm | int | YES | Package height in cm |  |
| product_width_cm | int | YES | Package width in cm |  |

## sellers

| Column | Type | Nullable | Meaning | Notes |
|---|---|---|---|---|
| seller_id | varchar(50) | NO | Unique seller ID |  |
| seller_zip_code | varchar(10) | YES | TODO |  |
| seller_city | varchar(100) | YES | Seller city |  |
| seller_state | varchar(5) | YES | Seller state (2-letter code) |  |