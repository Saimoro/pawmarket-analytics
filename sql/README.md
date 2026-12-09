# SQL workspace

The queries in [queries.sql](queries.sql) target PostgreSQL 15+ and use the table/column names from the workbook Data Model.

## Load the full generated dataset

From the repository root, generate the source tables first:

```bash
pip install -r requirements.txt
python scripts/generate_data.py --output-dir data/generated --seed 20261209
```

Create matching PostgreSQL tables, then import the CSVs with headers. Example using psql:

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
```

The small `data/sample/` preview is useful for checking field names and joins, but is too small for meaningful cohort, campaign or operational analysis.

## Query order and metric notes

- Run the full `queries.sql` file in one PostgreSQL session. Query 01 creates a temporary `monthly_financials` view used by Query 12.
- Query 01 aggregates each source fact to month before joining, to avoid fan-out.
- Revenue is recognized on successful delivery. Refunds and returns use their own event dates.
- Query 03 calculates paid first-touch CAC. It does not divide paid spend by all new customers.
- Query 04 uses selected order attribution for ROAS.
- Query 05 allocates monthly in-house courier payroll across in-house delivered orders for contribution-based ROMI.
- Query 08 excludes cancelled-before-dispatch orders from the dispatched delivery denominator.
- Query 09 reports both deliveries per active courier and per paid hour.
- Query 10 keeps third-party fees separate from in-house payroll.
