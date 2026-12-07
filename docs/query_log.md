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





\## Q6 Monthly delivery performance and reviews

1\. Business question: Is delivery performance or customer satisfaction getting worse over time?

2\. Query file: sql/04\_business\_queries/batch\_02.sql (Q6). Output: q06.csv

3\. Result (delivered orders, months with 100+ orders):

&#x20;  - Normal months: late 2.8% to 4.6%, avg review 4.14 to 4.31, low-review (1-2 stars) 9% to 13%. Example: Aug 2017 late 2.91%, review 4.31, low 9.39%.

&#x20;  - Nov 2017: late 12.4%, avg delivery 15.1 days, review 3.99, low reviews 16.57%.

&#x20;  - Feb 2018: late 14.14%, review 3.88, low 19.38%.

&#x20;  - Mar 2018 (worst): late 18.96%, avg delivery 16.2 days, review 3.81, low 21.17%.

&#x20;  - Apr 2018: late back to 4.5%, review 4.21, low 11.79%.

&#x20;  - Months with the highest late % (Nov 2017, Dec 2017, Feb 2018, Mar 2018) are also the months with the highest low-review %.

4\. What it means: Complaints did not rise steadily. They spiked in two windows (Nov-Dec 2017 and Feb-Mar 2018), and each spike lines up with a spike in late deliveries. The business recovered by Apr 2018.

5\. Decision it supports: Treat lateness in peak or stressed periods as the first problem to fix. Plan courier capacity before November and check what happened in Feb-Mar 2018.

6\. Caveats: Only delivered orders are counted. Jun-Aug 2018 show very short delivery (9.2, 8.9, 7.7 days), but orders still undelivered when the data ended are missing, so recent months look better than they are (ASSUMPTION, not verified). Months line up with each other (correlation), this does not prove lateness caused the low reviews.

7\. Follow-ups: What happened in Feb-Mar 2018 (which states, categories, sellers)? Was Nov 2017 lateness driven by volume (7,288 orders vs 4,478 in Oct)?



\## Q7 Review score distribution: late vs on-time

1\. Business question: How do review scores differ between late and on-time orders?

2\. Query file: batch\_02.sql (Q7). Output: q07.csv

3\. Result:

&#x20;  - On-time (89,447 reviewed orders): 62.26% gave 5 stars, 6.62% gave 1 star, 9.27% gave 1-2 stars (6.62 + 2.65).

&#x20;  - Late (6,382 reviewed orders): 16.53% gave 5 stars, 53.76% gave 1 star, 62.41% gave 1-2 stars (calc).

&#x20;  - A late order is about 8 times more likely to get 1 star (53.76 / 6.62, calc).

4\. What it means: Lateness changes the whole shape of the review distribution, not only the average. More than half of late orders get the lowest rating.

5\. Decision it supports: Late deliveries are the single biggest visible driver of complaints in this data, so delivery is the area to test first in Sprint 3.

6\. Caveats: Only orders with a review are included (153 late orders have none, calc), so unhappy or happy silent customers are not seen. Not controlled for category, state or seller yet. Correlation only.

7\. Follow-ups: Does the gap remain inside the same category and state? Do 1-star late orders mention delivery in the comment text?



\## Q8 Review vs size of delay

1\. Business question: Does a longer delay mean a worse review?

2\. Query file: batch\_02.sql (Q8). Output: q08.csv

3\. Result:

&#x20;  - On time or early: 89,447 orders, avg review 4.29, low-review 9.27%.

&#x20;  - Late 1-3 days: 1,852 orders, review 3.29, low-review 32.13%.

&#x20;  - Late 4-7 days: 1,748 orders, review 2.10, low-review 67.68%.

&#x20;  - Late 8-14 days: 1,447 orders, review 1.67, low-review 80.10%.

&#x20;  - Late 15+ days: 1,335 orders, review 1.72, low-review 78.35%.

4\. What it means: Reviews fall as delay grows, and the biggest damage happens early. Even 1-3 days late costs about 1 review point (4.29 to 3.29). After about a week late, reviews bottom out around 1.7.

5\. Decision it supports: Treat "late more than 3 days" as the alert threshold for customer care and proactive messages. Better delivery promises matter, because small slips already hurt.

6\. Caveats: The pattern (more delay, lower score) supports a lateness effect but does not prove it, since other problems can travel with late orders (damaged or wrong items). Delay is measured in whole days (DATEDIFF). Reviewed orders only.

7\. Follow-ups: Does the pattern hold inside one category and one state (Sprint 3)? What share of late orders are late by more than 3 days?



\## Q9 Where is the delay: seller or courier?

1\. Business question: Is the delay on the seller side or the courier side?

2\. Query file: batch\_02.sql (Q9). Output: q09.csv

3\. Result:

&#x20;  - On-time orders (89,941): seller dispatch 2.50 days, courier transit 7.93 days, total 10.94 days.

&#x20;  - Late orders (6,535): seller dispatch 5.42 days, courier transit 27.87 days, total 33.91 days.

&#x20;  - Late orders take about 22.97 extra days in total (calc). Courier transit is 19.94 of those (about 87%, calc) and seller dispatch is 2.92.

4\. What it means: Both stages are slower in late orders, but the extra time is mostly in the courier transit stage.

5\. Decision it supports: Start with logistics (courier performance, routes, carriers in the worst states). Treat slow seller dispatch (more than double on late orders) as a second action.

6\. Caveats: Late orders are defined by delivery vs promised date, so orders with very long transit are late almost by definition. This describes where the extra days sit, not who is to blame. Averages use whole days and only orders that have the needed timestamps.

7\. Follow-ups: Which states or routes have the longest transit? Do some sellers have much slower dispatch than others?



\## Q10 States with the highest late rate

1\. Business question: Which states are late most often, and how does the promise compare with reality?

2\. Query file: batch\_02.sql (Q10). Output: q10.csv

3\. Result (states with 500+ delivered orders):

&#x20;  - MA 17.43% late, CE 13.76%, BA 12.16%, RJ 12.10% (12,353 delivered orders, the largest volume in this list), PA 11.21%, ES 10.73%.

&#x20;  - Average promised delivery is 26 to 38 days against 15 to 24 actual days, about 10 days early on average (calc, e.g. RJ 27.0 vs 15.2, BA 30.1 vs 19.3).

&#x20;  - Average review in these states is 3.83 to 4.16, close to each other.

4\. What it means: The promise is padded by about 10 days, yet 10% to 17% of orders still miss it. So lateness is a long-tail problem (a minority of very slow orders), concentrated in the north-east states and RJ.

5\. Decision it supports: Prioritise RJ for volume and BA, CE, MA for rate. Investigate the slow tail, not the average delivery time.

6\. Caveats: Only states with 500+ delivered orders and only the top 10 by late %. Rate is not count: a big state with a lower rate can still have more late orders in total (not computed). State-level review averages differ little because most orders, even in high-late states, arrive on time. Q3 shows RJ review 3.90 while this query shows 3.96 because Q3 includes non-delivered orders and this one is delivered-only.

7\. Follow-ups: How many late orders in total per state? Is the slow tail linked to cross-state shipping (seller far from customer)?



\## Central question so far (descriptive, not causal)

\- Late orders: 6,535 of 96,476 delivered (6.77%, calc) average review 2.27 vs 4.29 for on-time.

\- Complaints spike when late deliveries spike (Nov 2017, Feb-Mar 2018), not in a steady rise.

\- The extra days sit mostly in courier transit, and the damage to reviews starts at 1-3 days late.

\- To prove it is lateness and not category, state or seller: controlled comparison in Sprint 3.





\## Q11 States with the most high spenders

1\. Business question: Which states have the highest share of high-spending customers?

2\. Query file: sql/04\_business\_queries/batch\_03.sql (Q11). Output: q11.csv

3\. Result (states with 500+ customers, ASSUMPTION: high spender = total spend of 500 BRL or more):

&#x20;  - PB: 11.82% high spenders (61 of 516). PA: 9.53% (90 of 944). MT: 7.93%. CE: 7.61%. MA: 7.00%.

&#x20;  - By money: BA high spenders bring 184,860 (194 customers), SC 169,147 (179 customers).

4\. What it means: The share of big spenders is highest in smaller north and north-east states, not in the big revenue states. High-spender revenue in absolute terms is still small per state (under 190,000).

5\. Decision it supports: A premium or loyalty offer could be tested first in PB, PA, CE and BA. Do not expect big revenue from it, the amounts are small.

6\. Caveats: The 500 BRL threshold is my assumption, a different cut-off changes the ranking. The list only shows the top 10 states by share, and SP is not in it. Small states have few customers, so percentages move easily.

7\. Follow-ups: Do high spenders in these states pay more freight and wait longer? Are they buying one expensive item or many items?



\## Q12 Products with no net sales

1\. Business question: How many products never produced a net sale?

2\. Query file: batch\_03.sql (Q12). Output: q12.csv

3\. Result: 222 of 32,951 products (0.67%, calc) have no sale outside canceled and unavailable orders.

4\. What it means: The catalog is almost fully active, dead stock is tiny.

5\. Decision it supports: No catalog clean-up is needed. Do not spend time on this.

6\. Caveats: "No net sale" includes products that were only ordered in canceled or unavailable orders. It cannot show products that were listed but never ordered at all, because the dataset only lists products that appear in orders (ASSUMPTION).

7\. Follow-ups: Do those 222 products sit in a few categories or sellers? Are they the unavailable ones?



\## Q13 Sellers with no net sales

1\. Business question: How many sellers never produced a net sale?

2\. Query file: batch\_03.sql (Q13). Output: q13.csv

3\. Result: 42 of 3,095 sellers (1.36%, calc) have no net sales. This explains why v\_seller\_performance has 3,053 sellers (3,095 minus 42).

4\. What it means: Nearly every registered seller sold something. The inactive group is small.

5\. Decision it supports: Seller onboarding is not the issue. Low priority.

6\. Caveats: Same limits as Q12, these may be sellers whose only orders were canceled or unavailable.

7\. Follow-ups: Are those 42 sellers all in canceled or unavailable orders? Which states are they in?



\## Q14 Cross-state vs same-state shipping

1\. Business question: Does cross-state shipping (seller state differs from customer state) mean slower delivery?

2\. Query file: batch\_03.sql (Q14). Output: q14.csv

3\. Result (delivered items):

&#x20;  - Cross state: 70,333 items, avg delivery 15.0 days, late 7.81%, avg review 4.02.

&#x20;  - Same state: 39,863 items, avg delivery 7.9 days, late 4.45%, avg review 4.20.

&#x20;  - Cross-state is 63.8% of items (calc: 70,333 / 110,196). It takes 7.1 days longer (calc), is late 1.75 times as often (calc), and gets 0.18 lower review (calc).

4\. What it means: Cross-state shipping is slower and a bit later, so distance is part of the lateness story. But the review gap is small compared with the late vs on-time gap (4.29 vs 2.27), so cross-state shipping alone does not explain the complaints.

5\. Decision it supports: Longer routes need a longer promised date and better courier planning, but this is not the biggest lever. Do not switch sellers by state without more evidence.

6\. Caveats: Item level, an order with 3 items counts 3 times. Delivered orders only. Most sellers may sit in a few states (for example SP), so "cross state" can mean "far from SP", this is not tested. Correlation only.

7\. Follow-ups: How does the late rate change by seller state? Does the late rate stay higher for cross-state when comparing inside one customer state (Sprint 3)?



\## Q15 Top 10 products by revenue

1\. Business question: Which individual products earn the most?

2\. Query file: batch\_03.sql (Q15). Output: q15.csv

3\. Result:

&#x20;  - Top product: health\_beauty item (id starting bb50f2e2) with 63,885 revenue from 195 units (about 328 per unit, calc).

&#x20;  - Top 10 products together: 450,386 revenue (calc), about 3.34% of the 13,494,401 items revenue (calc).

&#x20;  - Mix of high-price low-volume (computers: 35 units for 48,899, about 1,397 per unit, calc) and low-price high-volume (furniture\_decor: 527 units for 37,609, about 71 per unit, calc).

4\. What it means: No single product matters much, revenue is spread across a very long catalog. The best sellers are a mix of expensive items and cheap items sold many times.

5\. Decision it supports: No hero-product dependence, so one stock-out will not hurt revenue much. Focus on category and seller level, not individual products.

6\. Caveats: Items revenue is price only (no freight), non-canceled orders. units\_sold is item rows, not unique customers. Product names are not in the data, only ids and categories.

7\. Follow-ups: How do reviews look for these top 10 products? Are expensive items shipped late more often?



\## Q16 Seller revenue concentration

1\. Business question: How concentrated is seller revenue in the top sellers?

2\. Query file: sql/04\_business\_queries/batch\_04.sql (Q16). Output: q16.csv

3\. Result: 3,053 sellers, 13,494,401 items revenue. Top 10 sellers earn 13.2%, top 100 sellers (3.3% of sellers, calc) earn 45.25%.

4\. What it means: Revenue is moderately concentrated. A small group of sellers matters a lot, while the rest form a long tail.

5\. Decision it supports: Put seller quality checks and support on the top 100 sellers first, because that is where almost half of the money flows.

6\. Caveats: Items revenue only (price, no freight), net orders only. Concentration says nothing about quality.

7\. Follow-ups: Are the top 100 sellers also the late ones? Which states are they in?



\## Q17 Established sellers with the worst reviews

1\. Business question: Which established sellers (50 or more orders) have the worst reviews?

2\. Query file: batch\_04.sql (Q17). Output: q17.csv

3\. Result (10 lowest, all with 50+ orders):

&#x20;  - Avg review ranges from 2.33 to 3.33. The worst: seller 1ca7077d (SP, 115 orders) review 2.33, late 16.67%, dispatch 5.31 days.

&#x20;  - Seller 2eb70248 (SP) has 202 orders and 42,629 revenue, review 2.70, late 11.23%, dispatch 10.75 days.

&#x20;  - Seller 54965bbe (PR): late 30.14%, dispatch 15.14 days, review 3.00.

&#x20;  - 9 of the 10 have a late rate above the overall 6.77% (calc), and 6 of the 10 take more than 5 days to dispatch (calc).

&#x20;  - 6 of the 10 are in SP (calc).

4\. What it means: Poorly reviewed sellers are often late and slow to dispatch, so seller behaviour is part of the problem. The link is not perfect: seller 602044f2 dispatches in 1.45 days but still has review 3.14, so other issues (product quality) exist too.

5\. Decision it supports: Build a seller watch list (50+ orders, review below 3.5 and late above the average) and give these sellers a dispatch target.

6\. Caveats: Only sellers with 50+ orders, so small bad sellers are hidden. A seller's review mixes product quality, packaging and courier. Seller late % depends on the courier too. Numbers are per seller, no causation.

7\. Follow-ups: How many sellers are on such a watch list? How much revenue would be at risk if they left?



\## Q18 Seller dispatch speed vs lateness

1\. Business question: Does slow seller dispatch lead to late delivery and worse reviews?

2\. Query file: batch\_04.sql (Q18). Output: q18.csv

3\. Result (delivered orders, dispatch = approval to courier handover):

&#x20;  - Within 1 day: 43,914 orders, late 4.38%, review 4.27.

&#x20;  - 2-3 days: 28,648 orders, late 6.12%, review 4.17.

&#x20;  - 4-7 days: 18,390 orders, late 8.58%, review 4.04.

&#x20;  - More than 7 days: 5,509 orders, late 23.23%, review 3.53.

&#x20;  - The more-than-7-days group is 5.7% of orders (calc) but about 20% of all late orders (1,280 of 6,534, calc), and its late rate is 5.3 times the fastest group (calc).

4\. What it means: Slower dispatch means more lateness and lower reviews, and the damage jumps after one week of dispatch time.

5\. Decision it supports: Set a seller dispatch target of 3 days, and flag sellers above 7 days.

6\. Caveats: Late orders are mostly a courier-stage issue (Q9), so dispatch explains only a part. Orders with very slow dispatch may have other problems (stock, wrong item). Correlation only.

7\. Follow-ups: Which sellers are in the more-than-7-days group? Does the pattern hold inside the same category and state (Sprint 3)?



\## Q19 Same product bought again, by category

1\. Business question: In which categories do customers buy the same product again?

2\. Query file: batch\_04.sql (Q19). Output: q19.csv

3\. Result (customer bought the same product in 2 or more separate orders):

&#x20;  - sports\_leisure 58 pairs (58 customers), health\_beauty 42, home\_appliances 35, bed\_bath\_table 34, computers\_accessories 32.

&#x20;  - The 10 categories together have 303 pairs (calc), which is tiny next to 94,990 customers.

4\. What it means: Buying the same product again is very rare in this data. Repeat buying (3.04% of customers, 2,888) is mostly about different products.

5\. Decision it supports: Do not build a "reorder the same item" feature. Retention ideas should focus on cross-selling other products, in categories like sports\_leisure and health\_beauty.





\## Q21 Worst-reviewed categories and their lateness

1\. Business question: Which categories (500+ reviewed orders) have the worst reviews, and are they also late more often?

2\. Query file: sql/04\_business\_queries/batch\_05.sql (Q21). Output: q21.csv

3\. Result (net orders with a review):

&#x20;  - office\_furniture: 1,262 orders, avg review 3.62, low-review (1-2 stars) 22.66%, late 7.96%.

&#x20;  - bed\_bath\_table: 9,295 orders, review 3.97, low-review 16.66%, late 7.28%.

&#x20;  - telephony: review 4.01, low 15.27%. furniture\_decor: review 4.02, low 16.39%. computers\_accessories: review 4.04, low 15.73%.

&#x20;  - "unknown" category (products without a category): 1,425 orders, review 3.93, low 19.51%.

&#x20;  - Late rates of all these categories sit between 5.85% and 7.96%, close to the overall 6.77%. Low-review rates sit between 13.60% and 22.66%, while overall low-review is 14.69% (14,494 of 98,672 reviews, calc).

4\. What it means: Categories differ much more in reviews than in lateness. office\_furniture is only about 1.2 points later than average (calc) but has about 8 points more low reviews (calc). So lateness alone does not explain bad category reviews, product quality, damage or expectations probably matter too (ASSUMPTION, not tested).

5\. Decision it supports: Review office\_furniture, bed\_bath\_table and furniture\_decor for product or packaging problems, separately from delivery fixes.

6\. Caveats: An order with items from several categories counts in each. Late rate here is on net reviewed orders, the 6.77% overall is on delivered orders, so bases differ slightly. Only the 10 lowest-review categories with 500+ orders. Review text was not read. 1,425 orders have an unknown category, that is a data quality gap.

7\. Follow-ups: What do the comments of office\_furniture 1-star reviews say? Does the review gap between late and on-time remain inside each category (Sprint 3)?



\## Q22 Lost order rate by month

1\. Business question: How does the lost order rate (definition A: canceled + unavailable) change by month?

2\. Query file: batch\_05.sql (Q22). Output: q22.csv

3\. Result (months with 1000+ orders):

&#x20;  - Feb 2017: 3.48% (62 of 1,780). Mar 2017: 2.42% (65 of 2,682).

&#x20;  - From Apr 2017 to Dec 2017 mostly 1.1% to 2.0%. Nov 2017: 1.60% (121 of 7,544).

&#x20;  - 2018: Jan 1.13%, Feb 1.53%, Mar 0.60%, Apr 0.29% (20 of 6,939), May 0.58%, Jun 0.36%, Jul 0.94%, Aug 1.40% (91 of 6,512).

4\. What it means: Lost orders are small and mostly fell over time. They do not follow the late-delivery spikes: Mar 2018 had 18.96% late deliveries (Q6) but only 0.60% lost orders.

5\. Decision it supports: Cancellations are not what drives the complaint spikes, so they stay below delivery in priority. Watch the rise from 0.29% (Apr 2018) to 1.40% (Aug 2018).

6\. Caveats: Uses lost definition A only (1,234 orders overall). The rise in mid-2018 may be partly real and partly timing (statuses of recent orders may not be final, ASSUMPTION). Months under 1000 orders are hidden.

7\. Follow-ups: Are the Jul-Aug 2018 cancellations concentrated in certain sellers or categories?



\## Q23 Lost order rate by state

1\. Business question: Which states (1000+ orders) have the highest lost order rate?

2\. Query file: batch\_05.sql (Q23). Output: q23.csv

3\. Result: SP 1.48% (619 of 41,746), PR 1.23%, RJ 1.20% (154), MG 1.19%, GO 1.09%, BA 1.07%, SC 1.02%, CE 0.97%, RS 0.90%, DF 0.89%. SP holds 619 of the 1,234 lost orders, about 50% (calc).

4\. What it means: Rates are very close (0.89% to 1.48%), so no state has a cancellation crisis. SP has the highest rate even though its late rate is the lowest of the big states (Q3), so lost orders and late orders are different problems.

5\. Decision it supports: Cancellation fixes (stock accuracy, seller availability) are about SP volume, not a regional issue.

6\. Caveats: Top 10 states by rate, among states with 1000+ orders only. Orders of all statuses are in the base. Small differences between states could be chance.

7\. Follow-ups: Are SP lost orders mostly "unavailable" (stock problem) or "canceled" (customer choice)?



\## Q24 Freight cost by category

1\. Business question: Which categories carry the heaviest freight cost relative to item price?

2\. Query file: batch\_05.sql (Q24). Output: q24.csv

3\. Result (categories with 1000+ items, net orders):

&#x20;  - electronics 29.5% (freight 46,337 on 157,080 of items), office\_furniture 25.0%, furniture\_decor 23.7% (172,161 on 727,465), housewares 23.2%, telephony 22.0%, bed\_bath\_table 19.7% (204,422 on 1,035,964).

&#x20;  - Four categories from the bad-review list in Q21 (office\_furniture, bed\_bath\_table, telephony, furniture\_decor) also appear here (calc).

4\. What it means: In several categories the customer pays roughly 20% to 30% on top of the item price for shipping. Bulky categories overlap with the categories that have lower reviews.

5\. Decision it supports: Test free-shipping thresholds or regional shipping hubs for furniture and housewares. Check whether high freight makes customers more critical.

6\. Caveats: Overlap with low reviews is a pattern, not proof (heavy items may also be damaged more often). Ranking only includes categories with 1000+ items. Freight % is a ratio of totals, not an average per order. The overall freight share across all categories was not computed.

7\. Follow-ups: Does review score fall as freight % of the order rises? Is freight higher for cross-state routes?



\## Q25 Review comments by score

1\. Business question: How many reviews include a written comment, by score?

2\. Query file: batch\_05.sql (Q25). Output: q25.csv

3\. Result:

&#x20;  - 1 star: 8,706 of 11,363 have a comment (76.62%). 2 stars: 2,133 of 3,131 (68.13%).

&#x20;  - 3 stars: 43.50%. 4 stars: 31.23%. 5 stars: 35.86%.

&#x20;  - Overall 40,765 of 98,672 reviews have a comment (41.3%, calc). Low reviews (1-2 stars): 10,839 comments (calc), 74.8% of 14,494 low reviews (calc).

4\. What it means: Unhappy customers write much more often, so we have about 10,800 written complaints to read. That is enough to group complaints by topic.

5\. Decision it supports: Run a keyword analysis (late delivery, damaged, wrong item, missing item) on the 1-2 star comments in Sprint 3.

6\. Caveats: Comments are in Portuguese, keyword matching is rough and needs a manual check of about 50 reviews to report accuracy. About 25% of low reviews have no text. Whitespace-only comments counted as no comment.

7\. Follow-ups: What share of 1-2 star comments mention delivery vs product problems? Does that share differ between late and on-time orders?



\## Headline signals update

\- Late orders are 6.7% of reviewed delivered orders (6,382 of 95,829, calc) but produce 32% of all 1-2 star reviews among them (3,983 of 12,276, calc from Q7).

\- Cancellations (1.24% of orders) do not follow the complaint spikes.

\- Category differences in review score are larger than category differences in lateness, so category quality needs its own check.



6\. Caveats: Counts pairs of customer and product. My guess was that the top categories would be consumables, and the data does not show that (sports\_leisure and home\_appliances lead). Low counts, differences between categories are small and could be chance. Window is only about 2 years.

7\. Follow-ups: What is the gap in days between the first and the second order for repeat customers? Do repeat customers have better first-order reviews?



\## Q20 Payment methods and installments

1\. Business question: How do customers pay, and how many installments do they use?

2\. Query file: batch\_04.sql (Q20). Output: q20.csv

3\. Result (net orders):

&#x20;  - Credit card: 75,618 orders, 12,350,043 payments (78.5%, calc), average 3.51 installments.

&#x20;  - Boleto: 19,539 orders, 2,826,802 (18.0%, calc).

&#x20;  - Voucher: 3,745 orders, 349,874 (2.2%, calc). Debit card: 1,515 orders, 212,418 (1.3%, calc).

&#x20;  - The four rows add up to 15,739,137, exactly the net revenue (calc).

&#x20;  - Orders add up to 100,417 against about 98,207 net orders (calc), so about 2,200 orders used more than one payment method (calc).

4\. What it means: Credit card with installments is the main way to pay (almost 4 in 5 BRL). Boleto, a cash voucher paid offline, is the second one.

5\. Decision it supports: Keep installment options. Check boleto orders for payment delays or cancellation risk.

6\. Caveats: Orders paid with several methods are counted in each method, so order counts cannot be summed. Payment value includes freight and may include installment interest (ASSUMPTION). Average installments for boleto, voucher and debit are 1.0 by definition.

7\. Follow-ups: Do boleto orders cancel more often than credit card orders? Do more installments mean higher order value?



\## Q26 Repeat rate by first-order lateness

1\. Business question: Do customers whose first order arrived late come back less often?

2\. Query file: sql/04\_business\_queries/batch\_06.sql (Q26). Output: q26.csv

3\. Result (net orders, customer's first order):

&#x20;  - First order late: 6,348 customers, 161 came back (2.54%).

&#x20;  - First order on time: 86,945 customers, 2,664 came back (3.06%).

&#x20;  - First order not delivered: 1,697 customers, 63 came back (3.71%).

&#x20;  - Groups add up to 94,990 customers and 2,888 repeat customers, matching Q4 and the view check.

&#x20;  - Late first order means about 17% fewer repeat buyers (2.54 vs 3.06, calc).

4\. What it means: A late first order goes with a lower return rate, but the difference is small (0.52 points). Almost nobody returns in either group.

5\. Decision it supports: Late delivery is a weak retention lever in this data. Fix lateness for review and trust reasons first, and do not promise a big repeat-revenue gain.

6\. Caveats: Only 161 repeat customers in the late group, so the gap is noisy. A rough check (calc) puts it at about 2.5 standard errors, borderline, and Sprint 3 will test it properly. "Not delivered" customers (3.71%) include orders still in progress, so that group is not clean. The data window is only about 2 years, so people who returned later are missing. Correlation only.

7\. Follow-ups: Does the gap remain inside the same state and category? How long after the first order do repeat customers return?



\## Q27 Repeat rate by first-order review score

1\. Business question: Do customers with a bad first review come back less often?

2\. Query file: batch\_06.sql (Q27). Output: q27.csv

3\. Result (first order, reviewed):

&#x20;  - 1 star: 10,168 customers, 2.96% repeat. 2 stars: 2.68%. 3 stars: 2.99%. 4 stars: 2.77%. 5 stars: 3.17% (1,738 of 54,913).

&#x20;  - The whole range is 2.68% to 3.17%.

4\. What it means: Review score of the first order hardly predicts a return. Even 1-star customers return about as often (2.96%) as 5-star customers (3.17%).

5\. Decision it supports: Do not expect better reviews alone to fix retention. Repeat buying looks structurally low in this marketplace, so retention needs its own ideas (cross-sell, follow-up offers).

6\. Caveats: Repeat counts are small in every group. Customers who never reviewed are excluded. The short window cuts off later returns. 5 stars does not mean "will return", it means "was happy".

7\. Follow-ups: Is the repeat rate different by category of the first order? Do repeat customers buy cheaper or more expensive items?



\## Q28 Late routes (seller state to customer state)

1\. Business question: Which seller-state to customer-state routes (500+ items) are late most often?

2\. Query file: batch\_06.sql (Q28). Output: q28.csv

3\. Result (item level, delivered):

&#x20;  - SP to MA: 549 items, 22.2 days, late 19.67%, review 3.67. SP to CE: 1,091 items, late 13.66%.

&#x20;  - SP to RJ: 9,404 items, 16.0 days, late 13.49%, review 3.79. This one route is 43% of the 21,681 items in this top 10 (calc).

&#x20;  - SP to BA: 2,626 items, late 12.76%. SP to PA: 765 items, 23.3 days, late 11.76%.

&#x20;  - 9 of the 10 routes start in SP, the only other one is PR to RJ (late 11.12%).

4\. What it means: Late deliveries cluster on routes from SP to the north-east and to RJ. SP to RJ matters most because of volume, about twice the overall late rate of 6.77% (calc).

5\. Decision it supports: Ask the courier for a performance plan on SP to RJ first (volume), then SP to MA, CE and BA (rate). Offer longer promise dates on the slowest routes.

6\. Caveats: Item level, so multi-item orders count several times. Most sellers are probably in SP, so a lot of routes start there. This is not tested here. Only routes with 500+ items, top 10 by late rate. Late rate does not tell whether the seller or the courier is slow on that route (Q9 suggests mostly courier, but not tested per route).

7\. Follow-ups: What are late rates for routes inside RJ or inside MG? Which courier handles SP to RJ (not in this data)?



\## Q29 Single-seller vs multi-seller orders

1\. Business question: Are orders with items from several sellers delivered later?

2\. Query file: batch\_06.sql (Q29). Output: q29.csv

3\. Result (delivered orders):

&#x20;  - 1 seller: 95,201 orders, 12.5 days, late 6.85%, review 4.17.

&#x20;  - 2+ sellers: 1,275 orders (1.3% of delivered orders, calc), 9.1 days, late only 1.02%, but review just 2.86.

4\. What it means: Multi-seller orders look better on delivery (faster, rarely late) but have by far the worst reviews. So customers can be very unhappy without any late delivery.

5\. Decision it supports: Do not read "on time" as "no problem". Investigate multi-seller orders for split shipments (one parcel arrives, the rest do not).

6\. Caveats: Why is not proven. My ASSUMPTION is partial delivery: the delivery date may be set when the first parcel arrives, so the order looks on time while other items are missing. Test it by reading comments for missing items in Sprint 3. Only 1,275 orders, small group. Seller count is by distinct seller in the order.

7\. Follow-ups: How many of these 1,275 comments mention missing or not received items? Are the same sellers involved repeatedly?



\## Q30 Lateness vs promised delivery window

1\. Business question: Is lateness linked to how long the promised delivery window is?

2\. Query file: batch\_06.sql (Q30). Output: q30.csv

3\. Result (delivered orders, total 96,476):

&#x20;  - Promised under 15 days: 12,002 orders, actual 5.6 days, late 6.21%, review 4.32.

&#x20;  - 15-24 days: 39,932 orders, 10.9 days, late 7.62%, review 4.17.

&#x20;  - 25-34 days: 34,203 orders, 15.1 days, late 6.93%, review 4.11.

&#x20;  - 35+ days: 10,339 orders, 17.9 days, late 3.65%, review 4.07.

&#x20;  - The 35+ bucket is late about half as often as the 15-24 bucket (3.65 vs 7.62, calc).

4\. What it means: A longer promise lowers the late rate, but not by much, and reviews drift slightly down as deliveries get slower (4.32 to 4.07). Padding promises would lower "late" on paper without making delivery faster.

5\. Decision it supports: A cheap first action is to set promise dates by route (longer on slow routes like SP to MA), not to pad everything.

6\. Caveats: The promise window is not random. It is longer for far states, so state and distance are mixed into these numbers. Sales impact of longer promises (fewer orders) cannot be measured in this data (ASSUMPTION: a longer promise may reduce conversion). Whole-day arithmetic.

7\. Follow-ups: How wrong is the estimate per state (promised minus actual)? Which routes have both a short promise and a high late rate?



\## Hypothesis status after Sprint 2 (descriptive only)

\- Late delivery lowers review score: strongly supported (4.29 vs 2.27, Q7-Q8), not yet controlled.

\- Late delivery lowers repeat purchase: weak (2.54% vs 3.06%, Q26), small counts.

\- Cross-state shipping drives lateness: partly (7.81% vs 4.45%, Q14), worst on SP to north-east routes (Q28).

\- Certain categories or sellers drive bad reviews: yes. Categories differ more in reviews than in lateness (Q21), and weak sellers are late and slow to dispatch (Q17-Q18).

\- Cancellations and unavailable items cost revenue: small (1.68% of gross) and they do not follow complaint spikes (Q22).

