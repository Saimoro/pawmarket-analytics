# Synthetic source data

The repository includes a compact linked preview under `data/sample/`. The full deterministic 12-month dataset is generated locally by `scripts/generate_data.py`.

## Generate the full dataset

From the repository root:

```bash
pip install -r requirements.txt
python scripts/generate_data.py --output-dir data/generated --seed 20261209
```

The generator writes 15 CSV source tables and `qa_checks.csv`. The full seed run used for the README findings contains 42,608 orders, 13,788 customers and approximately 105k order-item rows. The compact checked-in sample is for schema inspection and quick SQL testing only; it is not the source of the headline findings.

**Dataset version:** v0.5.0  

## Source table inventory

| Table | Grain | Purpose |
|---|---|---|
| customers | One row per customer | First-touch acquisition and first successful-delivery cohort date (nullable for customers without a delivered order) |
| orders | One row per order | Order lifecycle, shipping revenue and order-level variable costs |
| order_items | One row per order line | Merchandise sales, discounts and historical COGS |
| products | One row per SKU | Product catalogue and category |
| deliveries | One final outcome per order | Delivery model, SLA, outcome and third-party fee |
| couriers | One row per in-house courier | Workforce roster |
| courier_monthly | One row per courier per month | Paid hours, hourly rate, overtime, bonus and payroll |
| refunds | One row per refund event | Merchandise and shipping refunds |
| returns | One row per return event / order line | Returned units and restockable COGS credit |
| compensations | One row per goodwill event | Incremental customer-recovery cost |
| fixed_costs | One row per cost category per month | Fixed operating expenses; courier payroll excluded |
| campaigns | One row per campaign | Paid acquisition and CRM campaign metadata |
| marketing_spend | One row per paid campaign per day | Spend, impressions and clicks |
| crm_activity | One row per CRM campaign per day | Sends, delivery, opens, clicks and direct cost |
| order_attribution | One selected touch per order | Single-touch campaign/channel attribution for ROAS and ROMI |

## Data rules

- All records are fictional and use USD.
- Order creation is distributed across the full calendar month; QA verifies that generated orders reach the first and last day of every month.
- Revenue is recognized on successful delivery (`deliveries.actual_datetime`).
- Orders are counted by creation date; revenue by successful-delivery date; delivery operations by their event timestamps.
- `orders.order_status` and `deliveries.delivery_status` must agree.
- A delivery has one final outcome per order. Failed attempts are not successful deliveries.
- Third-party fees are stored on third-party deliveries only. In-house courier payroll is stored in `courier_monthly`; do not charge both to the same delivery.
- Refunds, physical returns and customer compensation are separate events.
- Paid CAC uses customers with a paid first-touch channel and a non-NULL successful-delivery acquisition date. CRM and organic customers are excluded.
- ROAS attribution is separate from first-touch acquisition CAC.
- Aggregate one-to-many facts before joining to avoid fan-out.
- Customers without a successful delivered order retain NULL acquired_at; they are not assigned a synthetic month-end cohort date.
- Currency fields are rounded to cents at the point they are written to CSV.

## Quality checks

The generator writes `qa_checks.csv` with checks for primary keys, foreign keys, full-month order-date coverage, delivery status/timestamp consistency, attribution uniqueness, delivery-cost exclusivity and non-negative costs. The current generator has 22 checks. The script exits with an error if any check fails.

## Sample files

`data/sample/` contains a small, linked preview of all 15 tables. Use it to inspect columns and test basic joins. For cohort, channel and operational analysis, generate the full dataset first.
