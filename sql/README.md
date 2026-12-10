# SQL workspace — PawMarket v0.5.0

The analytical queries in [queries.sql](queries.sql) target PostgreSQL 15+ and use the table and column names from the workbook Data Model. The workbook **PawMarket_Project_Kickoff_v0.5.0.xlsx** is the reference for project-level metrics and business conclusions. SQL is an implementation of those definitions, not an independent authority.

## Generate the source data

From the repository root:

```bash
pip install -r requirements.txt
python scripts/generate_data.py --output-dir data/generated --seed 20261209
```

The generator creates 15 CSV source tables and `qa_checks.csv`. The checked-in `data/sample/` files contain only small schema previews and are not suitable for full cohort, campaign, or operational analysis.

## Load into PostgreSQL

Create the tables using the project schema, then import the CSVs with headers. The intended import order is:

```sql
\copy customers FROM 'data/generated/customers.csv' CSV HEADER;
\copy orders FROM 'data/generated/orders.csv' CSV HEADER;
\copy order_items FROM 'data/generated/order_items.csv' CSV HEADER;
\copy products FROM 'data/generated/products.csv' CSV HEADER;
\copy deliveries FROM 'data/generated/deliveries.csv' CSV HEADER;
\copy couriers FROM 'data/generated/couriers.csv' CSV HEADER;
\copy courier_monthly FROM 'data/generated/courier_monthly.csv' CSV HEADER;
\copy refunds FROM 'data/generated/refunds.csv' CSV HEADER;
\copy returns FROM 'data/generated/returns.csv' CSV HEADER;
\copy compensations FROM 'data/generated/compensations.csv' CSV HEADER;
\copy fixed_costs FROM 'data/generated/fixed_costs.csv' CSV HEADER;
\copy campaigns FROM 'data/generated/campaigns.csv' CSV HEADER;
\copy marketing_spend FROM 'data/generated/marketing_spend.csv' CSV HEADER;
\copy crm_activity FROM 'data/generated/crm_activity.csv' CSV HEADER;
\copy order_attribution FROM 'data/generated/order_attribution.csv' CSV HEADER;
ANALYZE;
```

## Query order and metric definitions

- Run all 13 queries in `queries.sql` in one PostgreSQL session. Query 01 creates the temporary `monthly_financials` view reused by Query 12.
- Query 01 aggregates each fact table to month before joining to prevent one-to-many fan-out.
- Revenue is recognized on successful delivery. Merchandise and shipping refunds reduce their respective revenue components in refund-event month.
- The operating-profit bridge follows the v0.5.0 Event-level Findings definition currently documented in `queries.sql`: restockable-return COGS credits and CRM direct costs are not included in this bridge. This definition must be checked against the workbook formulas before final sign-off.
- Query 03 calculates paid first-touch CAC; it does not divide paid spend by all new customers.
- Query 04 calculates attributed ROAS. ROAS is not a profitability metric.
- Query 05 calculates order-level contribution ROMI using its stated attribution and in-house payroll allocation assumptions. It is a separate campaign-economics view, not the monthly operating-profit bridge.
- Query 06 reports cohort retention by cohort age. Cohort definitions depend on valid acquisition dates; customers without a successful delivered order must not be assigned an artificial acquisition date.
- Query 08 excludes cancelled-before-dispatch orders from the dispatched-order denominator.
- Query 09 reports courier productivity and payroll metrics.
- Query 10 keeps third-party fees separate from in-house payroll.
- Query 12 reports monthly changes using the same operating-margin expression as Query 01.

## Validation boundary

The SQL file has been updated to align its monthly operating-profit calculation with the reported v0.5.0 workbook definition. A final numerical reconciliation is still required against the actual workbook formulas and a fresh PostgreSQL run. Do not treat this documentation update as proof that all outputs have been independently re-executed.
