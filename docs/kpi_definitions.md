\# KPI Definitions



| KPI | Definition | Source | Notes |

|---|---|---|---|

| Customers | COUNT(DISTINCT customer\_unique\_id) | customers | customer\_id is per order, never use it to count people |

| Gross payments | SUM(payment\_value) over all orders | order\_payments | Currency BRL |

| Net revenue | Gross payments excluding canceled and unavailable orders | v\_orders\_enriched | |

| Lost orders (def A) | order\_status in (canceled, unavailable) | orders | 1,234 orders |

| Undelivered orders (def B) | delivered\_ts IS NULL | orders\_clean | 2,965 orders. Always state A or B |

| Late order | DATE(delivered\_ts) > DATE(estimated\_ts) | orders\_clean | ASSUMPTION: compared at date level, delivered orders only |

| Delivery days | DATEDIFF(delivered\_ts, purchase\_ts) | orders\_clean | |

| Seller dispatch days | DATEDIFF(carrier\_ts, approved\_ts) | orders\_clean | |

| Courier transit days | DATEDIFF(delivered\_ts, carrier\_ts) | orders\_clean | |

| Review score | 1 to 5, latest review per order | order\_reviews\_clean | Only reviewers are visible (bias) |

| Repeat customer | customer\_unique\_id with more than 1 non-canceled order | v\_customer\_summary | |

