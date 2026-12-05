\# Query Log (Business-first format)



Currency: BRL. Data window: 2016-09-04 to 2018-10-17. Net = excluding canceled and unavailable orders.



\## Q1 Monthly orders and net revenue

1\. Business question: How do orders and net revenue trend month by month?

2\. Query file: sql/04\_business\_queries/batch\_01.sql (Q1). Output: reports/query\_results/q01.csv

3\. Result:

&#x20;  - 2016 is tiny (Sep 4 orders, Oct 324, Dec 1; no Nov rows).

&#x20;  - Jan 2017: 800 orders, 137,007 net. Jan 2018: 7,269 orders, 1,102,639 net (about 9x orders, calc).

&#x20;  - Peak month: Nov 2017 with 7,544 orders and 1,172,639 net, about 63% above Oct 2017's 4,631 orders (calc).

&#x20;  - From Jan to Aug 2018 monthly orders stayed between 6,167 and 7,269, with no further growth.

&#x20;  - Sep 2018 has 16 orders and Oct 2018 has 4: the data tail is incomplete.

4\. What it means: The business grew fast through 2017 and then plateaued in 2018. The November 2017 spike is likely a sales event such as Black Friday (ASSUMPTION, not verified in data).

5\. Decision it supports: Judge "sales are healthy" using Jan-Aug 2018 as the stable level. Plan staffing and delivery capacity for November peaks.

6\. Caveats: Orders count all statuses but net revenue excludes canceled/unavailable. 2016 and Sep-Oct 2018 are incomplete months, never read them as a decline. Oct 2018 net revenue is blank because its few orders have no valid payment value.

7\. Follow-ups: Is the Nov 2017 spike a single day? Did late delivery and review score get worse in the peak months?



\## Q2 Orders and money by order status

1\. Business question: How are orders and money split by order status?

2\. Query file: batch\_01.sql (Q2). Output: q02.csv

3\. Result:

&#x20;  - Delivered: 96,478 orders (97.02%), 15,422,462 payments.

&#x20;  - Shipped 1,107 (1.11%), canceled 625 (0.63%), unavailable 609 (0.61%), invoiced 314, processing 301, created 5, approved 2.

&#x20;  - Canceled + unavailable = 1,234 orders (1.24%) and 143,256 + 126,480 = 269,736 in payments (calc), which matches the earlier verified loss of about 269,735 (1.68% of gross).

&#x20;  - All status rows add up to about 16.009M, matching gross payments.

4\. What it means: Almost every order completes, so direct revenue loss from cancellations and unavailability is small (about 1.7% of money). The main problem is probably not cancellation volume.

5\. Decision it supports: Do not prioritize cancellation fixes first. Look at what happens to delivered orders (lateness, reviews).

6\. Caveats: "Lost orders" has two definitions: (A) canceled + unavailable = 1,234 orders, (B) no delivery date = 2,965 orders. This query uses A. Shipped orders (1,107) may still be in transit or stuck, status alone cannot tell.

7\. Follow-ups: How many shipped orders are old enough to count as stuck? What do the 775 orders without items look like by status?



\## Q3 Top 10 states by net revenue

1\. Business question: Which states bring the most revenue and how do they perform?

2\. Query file: batch\_01.sql (Q3). Output: q03.csv

3\. Result:

&#x20;  - SP: 41,127 orders, 5,878,936 net, avg review 4.21, late 4.49%. That is about 37% of total net revenue (calc: 5,878,936 / 15,739,137).

&#x20;  - SP + RJ + MG = 9,838,390, about 62.5% of net revenue (calc).

&#x20;  - RJ: late 12.11%, review 3.90. BA: late 12.16%, review 3.88. ES: late 10.73%, review 4.05.

&#x20;  - PR: late 4.04%, review 4.21. MG: late 4.57%, review 4.16.

4\. What it means: Revenue is concentrated in the south-east. RJ and BA have about 3x the late rate of SP/PR/MG and lower reviews, so lateness and reviews move together across states.

5\. Decision it supports: Delivery improvement should start with RJ, a big revenue state with high lateness and a 3.90 review.

6\. Caveats: This is correlation only, states differ in distance, categories and sellers. Late % is among orders that have a delivery date. Only the top 10 states by revenue are shown. ES (10.73% late, 4.05 review) does not fit the pattern as neatly.

7\. Follow-ups: Is lateness in RJ a seller-side or courier-side delay? Does the review gap remain within the same category?



\## Q4 Customer concentration and average spend

1\. Business question: Is revenue concentrated in a few customers, and what does a typical customer spend?

2\. Query file: batch\_01.sql (Q4). Output: q04.csv

3\. Result: 94,990 customers, total revenue 15,739,137 (matches verified net), average spend 165.69 per customer. Top customer spent 13,664.08, which is 0.0868% of revenue.

4\. What it means: There is no dependence on any single customer. Revenue is spread across a very large base of small buyers.

5\. Decision it supports: Retention efforts should target the mass of customers, not key-account management.

6\. Caveats: The average is a mean and can be pulled up by big spenders (median not computed). 94,990 is below 96,096 total customers because customers whose orders were all canceled/unavailable are excluded (about 1,106, calc). Customers are counted with customer\_unique\_id.

7\. Follow-ups: What is the median spend? What share of customers ordered more than once?



\## Q5 Top 10 categories by items revenue

1\. Business question: Which product categories earn the most?

2\. Query file: batch\_01.sql (Q5). Output: q05.csv

3\. Result:

&#x20;  - health\_beauty: 1,255,695 revenue, 8,800 orders, review 4.15.

&#x20;  - watches\_gifts: 1,198,185 revenue from only 5,604 orders (about 214 per order, calc) vs health\_beauty about 143 per order (calc).

&#x20;  - bed\_bath\_table: 9,399 orders (the most), 1,035,964 revenue, review 3.90.

&#x20;  - Lowest reviews in the top 10: bed\_bath\_table 3.90, furniture\_decor 3.92, computers\_accessories 3.95.

4\. What it means: Top revenue comes from a mix of categories, not one. High order volume does not mean high revenue (bed\_bath\_table). Some big categories have noticeably lower reviews.

5\. Decision it supports: Check bed\_bath\_table, furniture\_decor and computers\_accessories first for review problems (delivery vs product quality).

6\. Caveats: Revenue here is item price only, no freight. An order with items from several categories counts in each, so category order counts cannot be summed. avg\_review is per item row, approximate. Top 10 only. Low review is not proven to be caused by lateness yet.

7\. Follow-ups: Are those low-review categories also the late ones? Are they heavy or bulky (freight and delivery issues)?



\## Headline signals so far (descriptive, to be tested in Sprint 3)

\- Late orders: 6,535 with avg review 2.27 vs on-time 89,941 with avg review 4.29 (gap 2.02).

\- RJ and BA show about 12% lateness against about 4-5% in SP/PR/MG.

