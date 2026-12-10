# SQL workspace — PawMarket v0.5.0

The analytical queries in [queries.sql](queries.sql) target PostgreSQL 15+ and use the table and column names from the workbook Data Model. The workbook **PawMarket_Project_Kickoff_v0.5.0.xlsx** is the reference for project-level metrics and business conclusions. SQL is an implementation of those definitions, not an independent authority.

## Generate the source data

From the repository root:

```bash
pip install -r requirements.txt
python scripts/generate_data.py --output-dir data/generated --seed 20261209
python scripts/refresh_findings.py
```

The generator creates 15 CSV source tables and `qa_checks.csv`. The findings refresh writes the 2025 monthly financial and SLA metrics plus the February–September versus October–December comparison to `artifacts/findings_2025.json`. The checked-in `data/sample/` files contain only small schema previews and are not suitable for full cohort, campaign, or operational analysis.

## Load into PostgreSQL

Create all tables first by running `sql/schema.sql` in the target database. Then import the CSVs with headers in this order:

```sql
\\copy customers FROM 'data/generated/customers.csv' CSV HEADER;
\\copy products FROM 'data/generated/products.csv' CSV HEADER;
\\copy campaigns FROM 'data/generated/campaigns.csv' CSV HEADER;
\\copy couriers FROM 'data/generated/couriers.csv' CSV HEADER;
\\copy orders FROM 'data/generated/orders.csv' CSV HEADER;
\\copy deliveries FROM 'data/generated/deliveries.csv' CSV HEADER;
\\copy order_items FROM 'data/generated/order_items.csv' CSV HEADER;
\\copy courier_monthly FROM 'data/generated/courier_monthly.csv' CSV HEADER;
\\copy refunds FROM 'data/generated/refunds.csv' CSV HEADER;
\\copy returns FROM 'data/generated/returns.csv' CSV HEADER;
\\copy compensations FROM 'data/generated/compensations.csv' CSV HEADER;
\\copy fixed_costs FROM 'data/generated/fixed_costs.csv' CSV HEADER;
\\copy marketing_spend FROM 'data/generated/marketing_spend.csv' CSV HEADER;
\\copy crm_activity FROM 'data/generated/crm_activity.csv' CSV HEADER;
\\copy order_attribution FROM 'data/generated/order_attribution.csv' CSV HEADER;
ANALYZE;
```

## Query order and metric definitions

- Run all 13 queries in `queries.sql` in one PostgreSQL session. Query 01 creates the temporary `monthly_financials` view reused by Query 12.
- Query 01 aggregates each fact table to month before joining to prevent one-to-many fan-out.
- Revenue is recognized on successful delivery. Merchandise and shipping refunds reduce their respective revenue components in refund-event month.
- The operating-profit bridge includes restockable-return COGS credits and CRM direct costs. These are deducted/credited in the month of the return or CRM activity event, respectively.
- Query 03 calculates paid first-touch CAC; it does not divide paid spend by all new customers.
- Query 03 assigns a customer's acquisition month from the first successful delivery (`acquired_at`), while paid spend is grouped by calendar spend month. Orders delivered across a month boundary can therefore shift acquisition timing; interpret this as a monthly blended CAC proxy, not a click-to-purchase cohort CAC.
- Query 04 calculates attributed ROAS. ROAS is not a profitability metric.
- Query 05 calculates order-level contribution ROMI using its stated attribution and in-house payroll allocation assumptions. It is a separate campaign-economics view, not the monthly operating-profit bridge.
- Query 06 reports cohort retention by cohort age. Customers without a successful delivered order have NULL `acquired_at` and are excluded from acquisition cohorts and paid CAC denominators.
- Query 08 excludes cancelled-before-dispatch orders from the dispatched-order denominator.
- Query 09 reports courier productivity and payroll metrics.
- Query 10 keeps third-party fees separate from in-house payroll.
- Queries 01 and 12 restrict the reporting output to calendar year 2025 (`month_start >= DATE '2025-01-01' AND month_start < DATE '2026-01-01')). This excludes January 2026 deliveries that can appear because delivery events cross the generated order-year boundary.
- January 2025 has a left-boundary effect because no December 2024 orders exist in the generated dataset. Avoid using M01 as an unqualified baseline; compare complete-month averages such as February–September versus October–December when describing the operating trend.
- The refreshed comparable-period results are: average monthly net revenue $367.6k → $383.5k (+4.3%); operating profit $11.8k → $7.2k (−39.1%); operating margin 3.18% → 1.83% (−1.35 pp); delivery operating cost $42.1k → $48.3k (+14.8%); on-time delivery 85.66% → 78.62% (−7.04 pp).
- Q01 financials are grouped by successful-delivery month. Q12 on-time performance is grouped by dispatch month; the month basis differs.
- Query 12 reports monthly changes using the same operating-margin expression as Query 01.

## Validation boundary

The 2025 findings refresh uses the same event generator and reproduces the financial and SLA definitions of Q01/Q12. The GitHub Actions workflow runs the generator tests, CLI generation and findings refresh, then archives the JSON output. A full numerical re-execution of all 13 SQL statements against PostgreSQL remains a separate validation step. The operating-profit bridge must reconcile to the canonical metric definitions in the workbook, including restockable-return COGS credits and CRM direct costs.
