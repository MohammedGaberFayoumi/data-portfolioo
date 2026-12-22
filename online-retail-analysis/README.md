# Online Retail II: Revenue, Customers and Cancellations

An analysis of two years of real transactions from a UK online gift-ware retailer. It answers one question:

> How is revenue distributed across time, countries, products and customers, and how much leaks out through cancellations?

Cleaning is the main part of this project. The raw file mixes sales with cancellations, postage, bank fees, bad-debt entries, stock write-offs, duplicates and sales without a customer ID. Every cleaning decision below has a row count and a reason.

## Data

- **Dataset:** Online Retail II, UCI Machine Learning Repository
- **Citation:** Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- **Page:** https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **Content:** every transaction of a UK-registered online retailer from 1 Dec 2009 to 9 Dec 2011. 1,067,371 rows, 8 columns. The company mainly sells all-occasion gift-ware, and many customers are wholesalers.
- **Currency:** not stated in the dataset documentation. The company is UK-based, so values are treated as GBP. This is an assumption.
- **License:** check the terms on the UCI page before reusing the data. The raw file (95 MB) is not stored in this repo. \`scripts/download_data.py\` fetches it.

## Method

1. Download and combine the two sheets of the source file into one CSV.
2. Clean the data, logging the rows removed at each step (\`data/processed/cleaning_log.csv\`).
3. Split the clean data into **sales** and **cancellations** (invoice numbers starting with "C").
4. Aggregate by month, country, product and customer with pandas. Revenue is \`Quantity x UnitPrice\`. Net revenue is sales plus the (negative) cancellation values.
5. Segment customers with a rule-based RFM scheme (Recency, Frequency, Monetary).

## Cleaning decisions

| Step | Rows removed | Why |
|---|---:|---|
| Raw file | 0 (1,067,371 rows) | |
| Exact duplicate rows | 34,335 | Most likely double entries. Revenue falls 2.4% (£20.81m to £20.32m). A customer can legitimately repeat a line on one invoice, so this is a judgment call. |
| Non-merchandise lines (postage, Amazon fees, bank charges, manual entries, bad debt, vouchers, test items) | 5,800 | They are not product sales. The biggest are Dotcom postage (+£310k), Amazon fees (-£222k) and bad debt (-£148k). |
| Zero-price lines and negative quantities that are not cancellations | 5,964 | Stock write-offs with notes such as "damaged" and "check". 99.0% have no customer ID. |
| Two bulk orders entered and cancelled 12 and 16 minutes later | 4 | 80,995 paper craft kits (£168k) and 74,215 storage jars (£77k), same customer, product and quantity. They net to zero but would distort cancellation rates. |
| Remaining | 1,003,355 sales lines and 17,913 cancellation lines | Cancellations are kept and analysed on their own, not dropped or hidden inside net figures. |

Sales lines with no Customer ID are **kept** for revenue, country and product analysis. They are 22.6% of sales lines and 13.3% of sales revenue. They are excluded only from customer-level analysis.

## Findings

All numbers come from \`analysis.ipynb\`.

**1. Revenue is highly seasonal, with a September to November peak.** Gross sales were £19.40m and cancellations £0.47m, so net revenue was £18.93m. September to November produced 36.1% of net revenue in the first full year and 37.5% in the second. November alone was £1.39m in 2010 and £1.43m in 2011, against £525k in February 2010. Growth between the two comparable 12-month windows (Dec 2009 to Nov 2010, then Dec 2010 to Nov 2011) was modest: £9.16m to £9.33m, +1.9%.

![Net revenue by month](images/01_monthly_net_revenue.png)

**2. The UK is 85.4% of net revenue, and export revenue comes from few buyers.** Non-UK net revenue is £2.76m across 42 countries. The top 5 export markets make up 71.9% of it. EIRE earned £603k from only 3 customers with an ID, and the Netherlands £546k from 22. Germany (107 customers) and France (93) have a wider base. EIRE and the Netherlands depend on a handful of accounts.

![Top export markets](images/02_top_export_markets.png)

**3. The best sellers matter, but the range is wide.** The company sold 4,895 distinct products. The top 10 produce 7.6% of net revenue and the top 100 produce 28.8%. It takes 1,049 products (21.4% of the range) to reach 80% of revenue. The top two are the Regency Cakestand 3 Tier (£314k) and the White Hanging Heart T-Light Holder (£248k).

![Top products](images/03_top_products.png)

**4. Customer revenue is concentrated.** Of 5,852 customers with an ID, the top 1% (59) bring 31.4% of attributed sales, the top 10% bring 63.4% and the top 20% bring 76.9%. 72.3% of customers ordered at least twice. The largest single customer is 3.5% of attributed sales.

![Customer concentration](images/04_customer_concentration.png)

**5. A third of customers produce over three quarters of sales, and a group of frequent buyers has gone quiet.** In the RFM segments, "Champions" (recent and frequent) are 34.7% of customers and 77.3% of sales. "At risk" customers (frequent, but a median of 246 days since the last order) are 15.3% of customers and 12.0% of sales. "Lapsed, low frequency" customers are 34.7% of customers and 6.8% of sales.

![RFM segments](images/05_rfm_segments.png)

**6. Cancellations are small in value but regular.** Cancelled value is 2.4% of gross sales. There are 18.7 credit notes for every 100 sales invoices. The monthly cancellation rate has a median of 2.3% and a peak of 6.5% (April 2011). The top 10 customers account for 28.1% of cancelled value.

![Cancellation rate](images/06_cancellation_rate.png)

**Trading pattern.** Almost no sales are recorded on Saturdays (0.1%). Sunday is 9.2% of sales and Thursday is the strongest day at 20.7%. 75.1% of sales happen between 10:00 and 15:59.

## Recommendations

These follow from the numbers above. They are suggestions to test, not conclusions the data proves.

1. **Plan stock and staffing for September to November.** About 37% of yearly net revenue lands in three months, in both years.
2. **Run a win-back campaign for the "At risk" segment.** 896 customers who ordered frequently have not ordered for about eight months, and they were 12.0% of sales.
3. **Protect the top accounts.** A small number of customers drive a large share of revenue, and EIRE and the Netherlands rest on very few accounts. Account management for them is cheap compared with the revenue at stake.
4. **Review the products with the highest cancellation-to-sales ratios.** The ratio is high on lines such as the Pantry Chopping Board (82%) and White Cherry Lights (36%). The reason (quality, wrong description, wholesale returns) is not in the data and needs to be checked.

## What I'd look at next

- **Match each credit note to the sale it reverses.** Cancellations are counted as their own lines, so the monthly rate is indicative and the 6.5% peak in April 2011 cannot be traced to a product. Customer ID, stock code, quantity and price sit on both sides of the file, so a match on customer and product inside a time window would turn the headline 2.4% into a return rate per product, and test whether the Pantry Chopping Board's 82% ratio is one product problem or a few wholesale returns.
- **Price the revenue that has no customer ID.** Those lines are 22.6% of sales lines and 13.3% of revenue. Grouped by country, product and month they would show whether the gap is random or a segment (cash and one-off wholesale accounts) that findings 4 and 5 leave out entirely.
- **Re-run the country and product tables without the duplicate rule.** Removing 34,335 exact duplicates took 2.4% of revenue out. If the top export markets or the top products reorder on the raw file, the cleaning choice is doing some of the storytelling and the page should say so.
- **Open the basket.** Invoice numbers are intact, so lines group into orders: lines per order, and which products are bought together. That is the move from "what sells" to "what sells with what", and it needs nothing outside this file.
- **Test the November peak for discounting.** Unit price is recorded per line, so the November peak (£1.39m in 2010, £1.43m in 2011) can be split into more orders at the same price or the same orders at lower prices, before reading it as a pure demand story.

## Limitations

- **Two years of one company.** Seasonality is based on two autumns. With December 2011 incomplete, there is no second full December.
- **Revenue is price times quantity.** There are no costs, so there are no margins or profit. High revenue does not mean high profit.
- **Currency is assumed.** See the Data section.
- **Customer IDs are missing for 13.3% of sales revenue.** Customer analysis covers 86.7% of sales revenue. Findings 4 and 5 describe identified customers only.
- **Cancellations are not matched to original sales.** A credit note may relate to a sale in an earlier month, so the monthly cancellation rate is indicative. The reason for a cancellation is not recorded.
- **Wholesale buyers.** Some customers are likely to be resellers and many order in bulk. A few accounts can move country and customer totals, as the EIRE result shows.
- **Cleaning rules are judgment calls.** Removing duplicates cut sales revenue by 2.4%. Treating the two large reversed orders as errors is an inference from the timing, customer and quantity, not a recorded fact.
- **RFM segments are rule-based.** They use quartile scores and simple rules, not a fitted model. Different cut-offs would give different segment sizes.
- **Association only.** Nothing here shows what causes the patterns.

## Reproduce

\`\`\`bash
pip install -r requirements.txt
python scripts/download_data.py # about 2 minutes, writes data/raw/online_retail_II.csv
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
\`\`\`

## Repository layout

\`\`\`
.
├── README.md
├── analysis.ipynb # cleaning, analysis and charts, executed
├── requirements.txt
├── .gitignore # keeps the raw data out of git
├── scripts/
│ └── download_data.py # downloads and combines the UCI source file
├── data/
│ └── processed/ # small aggregate CSVs produced by the notebook
└── images/ # charts used in this README
\`\`\`

## Tools

Python, pandas, NumPy, Matplotlib, Jupyter.
