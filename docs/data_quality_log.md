# Data Quality Log

Run: 2026-12-05 23:29

## Row counts
```
                            table    rows
                        customers   99441
                      geolocation 1000163
                geolocation_clean   19015
                      order_items  112650
                   order_payments  103886
                    order_reviews   99223
              order_reviews_clean   98672
                           orders   99441
                     orders_clean   99441
product_category_name_translation      71
                         products   32951
                   products_clean   32951
                          sellers    3095
```

## Duplicate keys (rows minus distinct)
```
                    chk  dup
        orders.order_id    0
  customers.customer_id    0
    products.product_id    0
      sellers.seller_id    0
order_reviews.review_id  814
 order_reviews.order_id  551
```

## Orphan checks (should be 0 unless noted)
```
                                chk   n
                items without order   0
              items without product   0
               items without seller   0
            orders without customer   0
orders without payment (expected 1)   1
               orders without items 775
              reviews without order   0
```

## Missing dates in orders (NULL means a business state, keep it)
```
 no_approved  no_carrier  no_delivered
       160.0      1783.0        2965.0
```

## Date range of data
```
        first_order          last_order
2016-09-04 21:15:19 2018-10-17 17:30:18
```

## Order status split
```
order_status  orders   pct
   delivered   96478 97.02
     shipped    1107  1.11
    canceled     625  0.63
 unavailable     609  0.61
    invoiced     314  0.32
  processing     301  0.30
     created       5  0.01
    approved       2  0.00
```
## Findings and decisions
- order_reviews: 1 row had zero dates in both date columns. Converted to NULL in order_reviews_clean, row kept.
- order_reviews: 814 duplicate review_id and 551 orders with multiple reviews. order_reviews_clean keeps the latest review per order (98,672 rows).
- 775 orders have no items. To be checked by order_status in Sprint 2.
- Data covers 2016-09-04 to 2018-10-17 only. Findings are limited to this window.
- products_clean: products without a category are labelled unknown (1,425 reviewed orders in Q21). Not removed.
- orders timestamps: 1,359 orders have carrier handover before approval and 23 orders have delivery before carrier handover (source inconsistency). Orders kept. Negative stage durations set to NULL for dispatch and courier analysis, flagged in carrier_before_approval and delivered_before_carrier.
- Python validation notebook: 26 PASS, 2 FAIL. The 2 FAIL are the timestamp-order checks above, documented as known source issues.
