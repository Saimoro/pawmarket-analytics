# Synthetic source data

This directory will contain event-level synthetic CSV source tables and reproducible generation scripts.

**Current status:** source generation has not started. No CSV datasets or generator are published yet.

## Planned source tables

The final table list and exact columns must match the approved workbook Data Model and Data Dictionary. Current planned entities include:

- Customers and products.
- Orders and order items.
- Deliveries and couriers, including courier-monthly paid hours and payroll.
- Refunds, physical returns and incremental customer compensations.
- Marketing campaigns, campaign spend and customer/order attribution.
- CRM activity and fixed operating costs where required by the financial model.

The six-table list often used for a quick demo (customers, orders, order_items, deliveries, couriers and marketing_spend) is not sufficient by itself to reconstruct every financial metric in this case.

## Generation contract

Before publishing data, the generator must:

1. Use a fixed random seed and document the generation parameters.
2. Respect each table's documented grain, primary key and foreign keys.
3. Generate coherent order lifecycles and timestamps.
4. Keep order status, payment state, delivery outcome and revenue-recognition rules consistent.
5. Recognize revenue on successful delivery; assign orders, revenue and delivery activity to their respective event dates.
6. Keep third-party delivery fees and in-house courier payroll mutually exclusive for each delivery.
7. Keep refunds, physical returns and customer compensation as separate events.
8. Enforce one valid first-touch acquisition assignment per customer; campaign attribution for orders must follow a documented model.
9. Reconcile source-level amounts to monthly financial aggregates.
10. Include automated checks for uniqueness, referential integrity, event chronology and allowed status combinations.

## Public/private boundary

All records must be fictional and contain no real personal data. Private ground truth (including any planted intervention timing or intended causal pattern) must remain outside this public directory. Public data should support a fair investigation without exposing the answer in advance.

## Planned outputs

CSV files will be added only after the schema and business rules are approved and the generated records pass QA. A generator script and requirements file will document how to reproduce them.