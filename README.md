# Banking & Credit Risk Analytics

**Which repayment groups have high default rates, and where do most defaults actually occur?**

[Download Power BI project](https://github.com/abdallasaad35/banking-credit-risk-analytics/archive/refs/heads/main.zip) · [SQL](portfolio.sql) · [DAX](Measures.dax) · [Egyptian Arabic walkthrough](Interview-AR.md)

![Default rates and shares by September code](Overview.svg)

## Power BI gallery

Select a page to see the full Power BI Desktop export. Open the project for interactive filters and scrollable tables.

### 01 · September repayment status

The 2+ group had a 69.55% default rate but accounted for just 32.81% of all defaults. A high rate and a large share of cases answer different questions.

[![September repayment status in Power BI](reports/page-1.png)](reports/page-1.png)

### 02 · August to September

Among clients flagged in just one of these two months, the default rate was 65.69% for September only and 41.61% for August only.

[![August to September in Power BI](reports/page-2.png)](reports/page-2.png)

### 03 · Six months of repayment history

Compare the default rate with the number of clients in each group. Only 938 clients met the threshold in all six months.

[![Six months of repayment history in Power BI](reports/page-3.png)](reports/page-3.png)

## A portfolio review in three questions

1. **September status.** Of 3,130 clients with a repayment code of 2 or above, 2,177 defaulted the next month. That is 69.55% within the group but only 32.81% of all defaults. A report focused exclusively on this group would miss 4,459 defaults. Keep the other groups visible in monthly monitoring.
2. **Recent change.** Among clients crossing the 2+ threshold in September only, 651 of 991 defaulted (65.69%). Among those above the threshold in August only, 945 of 2,271 defaulted (41.61%). Both groups met the threshold once, but the more recent status matters descriptively. Check this pattern across additional observation dates before drawing conclusions.
3. **Persistence.** The default rate was 12.75% for zero qualifying months and 77.40% for six. It dips from 58.93% for four months to 57.12% for five. Show counts alongside rates and avoid assuming a steady increase.

## Explore without a database

Unzip the project and open **Portfolio.pbip** in Power BI Desktop. Choose **Home → Refresh** to load the embedded aggregates. Each page has its own independent table. Click a bar to inspect its group and click again to reset. Never add client counts across pages. The three views describe the same 30,000 clients.

For Excel, import any [aggregate CSV](outputs) using Data → From Text/CSV. [Excel.pq](Excel.pq) is an optional Power Query template for a blank query. Set its file path before using it.

## Rebuild and audit

Use Python 3.11+, SQL Server with ODBC Driver 18 and access to temporary tables. From the repository root on Windows:

```powershell
python -m pip install -r requirements.txt
python analyze.py
python build_report.py
python overview.py
```

The default connection is Windows authentication on localhost using tempdb. For other servers set CREDIT_SQL privately with a suitable ODBC connection string. No persistent database objects are created. The Power BI model is an aggregate snapshot. Regenerate before reopening if source results change.

- [Python](analyze.py) checks the download checksum, unique client IDs, nulls, valid codes, binary outcomes and positive limits. It loads only nine columns into a session-local SQL table. Demographic attributes are excluded.
- [SQL](portfolio.sql) derives the three views with CTEs, CROSS APPLY, CASE, aggregation and a window total. BIGINT protects summed limits from integer overflow.
- pandas independently reconstructs all 14 groups, comparing client counts, defaults, limits and limits on defaulted accounts. Each view must reconcile to 30,000 clients and 6,636 defaults. Run with assertions enabled.
- [Power BI generator](build_report.py) embeds the three CSVs with Power Query. The report contains 18 DAX measures. Default rate uses the filtered client count. Share of defaults removes group filters from the denominator. Limit share in default divides the sum of credit limits on defaulted accounts by all limits in the selection (17.18% overall). Limits are in NT dollars. They are neither outstanding balances nor realized losses.

## Data and scope

I. Yeh (2009), [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include field selection, renaming, grouping and aggregation. Only aggregate data is published here.

April–September 2005 maps to PAY_6, PAY_5, PAY_4, PAY_3, PAY_2, PAY_0. Code 2+ denotes a reported delay of at least two months. Codes 0 and -2 lack clear definitions in the source description, so nonpositive codes are grouped without assigning a payment meaning. The target is the source's next-month default flag. One historical cohort cannot establish causality, current market performance or future losses. This is a descriptive portfolio study, with no individual credit decisions or predictive scoring.
