# Data Quality Log

Run: 2026-12-07 18:51

## Row counts
```
                            table    rows
                        customers   99441
                      geolocation 1000163
                geolocation_clean   19015
                      order_items  112650
                   order_payments  103886
                    order_reviews   99224
              order_reviews_clean   98673
                           orders   99441
                     orders_clean   99441
product_category_name_translation      71
                         products   32951
                   products_clean   32951
                          sellers    3095
               v_customer_summary   94990
                v_orders_enriched   99441
             v_seller_performance    3053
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