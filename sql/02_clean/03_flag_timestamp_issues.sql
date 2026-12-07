ALTER TABLE orders_clean
  ADD COLUMN carrier_before_approval TINYINT NULL,
  ADD COLUMN delivered_before_carrier TINYINT NULL;

UPDATE orders_clean SET
  carrier_before_approval = CASE WHEN carrier_ts < approved_ts THEN 1 ELSE 0 END,
  delivered_before_carrier = CASE WHEN delivered_ts < carrier_ts THEN 1 ELSE 0 END;

UPDATE orders_clean SET approval_to_carrier_days = NULL WHERE carrier_before_approval = 1;

UPDATE orders_clean SET carrier_to_customer_days = NULL WHERE delivered_before_carrier = 1