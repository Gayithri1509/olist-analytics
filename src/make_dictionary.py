from sqlalchemy import text

from config import ROOT, get_engine

# (table, column) overrides first, then plain column name
MEANING = {
    ("customers", "customer_id"): "Per-ORDER customer key (a repeat buyer gets a new one each order)",
    ("orders", "customer_id"): "Links the order to customers.customer_id (per-order key)",
    "customer_unique_id": "Real person ID. Use this to count customers",
    "customer_zip_code_prefix": "First 5 digits of customer zip code",
    "customer_city": "Customer city",
    "customer_state": "Customer state (2-letter code, 27 states)",
    "order_id": "Unique order ID",
    "order_status": "Order stage: delivered, shipped, canceled, unavailable, invoiced, processing, created, approved",
    "order_purchase_timestamp": "When the customer placed the order",
    "order_approved_at": "When payment was approved",
    "order_delivered_carrier_date": "When the seller handed the order to the courier",
    "order_delivered_customer_date": "When the customer actually received it",
    "order_estimated_delivery_date": "Delivery date promised to the customer",
    "order_item_id": "Item number inside the order (1, 2, 3...)",
    "product_id": "Unique product ID",
    "seller_id": "Unique seller ID",
    "shipping_limit_date": "Deadline for the seller to hand the item to the courier",
    "price": "Item price (BRL)",
    "freight_value": "Shipping cost for that item (BRL)",
    "payment_sequential": "Payment number when an order is paid in several parts",
    "payment_type": "Method: credit_card, boleto, voucher, debit_card",
    "payment_installments": "Number of installments chosen",
    "payment_value": "Amount of that payment row (BRL)",
    "review_id": "Review ID",
    "review_score": "Customer rating, 1 (worst) to 5 (best)",
    "review_comment_title": "Optional review title (Portuguese)",
    "review_comment_message": "Optional review text (Portuguese)",
    "review_creation_date": "Date the review survey was sent",
    "review_answer_timestamp": "When the customer submitted the review",
    ("products", "product_category_name"): "Product category (Portuguese)",
    ("product_category_name_translation", "product_category_name"): "Category name in Portuguese (join key)",
    "product_category_name_english": "Category name in English",
    "product_name_lenght": "Characters in product name (spelling 'lenght' is original)",
    "product_description_lenght": "Characters in product description (spelling is original)",
    "product_photos_qty": "Number of product photos",
    "product_weight_g": "Product weight in grams",
    "product_length_cm": "Package length in cm",
    "product_height_cm": "Package height in cm",
    "product_width_cm": "Package width in cm",
    "seller_zip_code_prefix": "First 5 digits of seller zip code",
    "seller_city": "Seller city",
    "seller_state": "Seller state (2-letter code)",
    "geolocation_zip_code_prefix": "First 5 digits of zip code (join key)",
    "geolocation_lat": "Latitude",
    "geolocation_lng": "Longitude",
    "geolocation_city": "City name",
    "geolocation_state": "State code",
}

NOTES = {
    ("customers", "customer_id"): "Do NOT count customers with this",
    "customer_unique_id": "96,096 distinct vs 99,441 customer_id",
    "order_status": "Two 'lost order' definitions exist: always state which one you use",
    "order_approved_at": "NULL has business meaning, never delete",
    "order_delivered_carrier_date": "NULL has business meaning, never delete",
    "order_delivered_customer_date": "NULL = not delivered / canceled, keep it",
    "payment_value": "Orders can have several payment rows; SUM per order before joining",
    "review_id": "Duplicates possible, check in DQ log",
    "review_score": "Only customers who reviewed are visible (bias)",
    "review_comment_message": "Many NULLs; Portuguese text",
    "product_category_name": "Some NULLs possible; translate via translation table",
    "geolocation_zip_code_prefix": "Many rows per zip; aggregate (avg lat/lng) before joining",
}


def pick(d, t, c):
    return d.get((t, c), d.get(c, ""))


SQL = """
SELECT table_name, column_name, column_type, is_nullable
FROM information_schema.columns
WHERE table_schema = DATABASE()
ORDER BY table_name, ordinal_position
"""

lines = ["# Data Dictionary", "", "Schema: learn_olist. Currency: BRL.", ""]
current = None
missing = []
with get_engine().connect() as conn:
    for t, c, ty, n in conn.execute(text(SQL)):
        if t != current:
            current = t
            lines += ["", f"## {t}", "",
                      "| Column | Type | Nullable | Meaning | Notes |",
                      "|---|---|---|---|---|"]
        m = pick(MEANING, t, c)
        if not m:
            missing.append(f"{t}.{c}")
        lines.append(f"| {c} | {ty} | {n} | {m or 'TODO'} | {pick(NOTES, t, c)} |")

(ROOT / "docs" / "data_dictionary.md").write_text("\n".join(lines), encoding="utf-8")
print("done. Columns still TODO:", missing)