# Workbook Guide — PawMarket v0.5.1

Start with Project Brief, Decision Log and Analysis Plan. Review Data Model, Data Dictionary and Metrics Dictionary before interpreting financial and dashboard sheets. The Financial Model and original dashboards remain synthetic scenario outputs; Event-level Findings and Event-level Monthly report the separate seeded event-level dataset.

| Sheet | Purpose | Guardrail |
|---|---|---|
| Project Brief | Objective, scope and scenario | Quality-of-growth deterioration, not revenue contraction |
| Decision Log | Agreed decisions and open items | Treat only Confirmed entries as approved rules |
| Analysis Plan | Investigation workstreams | Planned sequence, not completed analysis |
| Data Dictionary | Field-level source definitions | Use for source design and QA |
| Data Model | Grains, keys and relationships | Aggregate one-to-many tables before joining |
| Metrics Dictionary | Metric formulas and caveats | Keep numerator, denominator and exclusions consistent |
| Task Tracker | Work status | Generator, QA and SQL execution are validated; workbook findings refreshed |
| Data Template | Monthly operating snapshot | `total_new_customers` is all-source; paid first-touch customers and CAC are separate |
| Model Assumptions | Editable scenario drivers | Synthetic anchors, not observed business parameters |
| Financial Model | Monthly P&L and checks | Contribution before paid marketing includes net shipping revenue; scenario margin range is flagged |
| Marketing Inputs | Campaign-month starter data | Paid first-touch customers are not total new customers |
| Delivery Inputs | Monthly delivery operations | No intervention date or delivery-model split is disclosed |
| Executive Dashboard | High-level business view | Scenario prototype; not the event-level result |
| Event-level Findings | Comparable-period scorecard, endpoint reference and conclusions | Uses 2025-only SQL results; January 2025 is boundary-affected |
| Event-level Monthly | 12 monthly Q01 financial and Q12 SLA metrics | Financials use successful-delivery month; on-time rate uses dispatch month |
| Marketing Dashboard | Paid acquisition scorecard | CRM/retention is separate |
| Delivery Dashboard | Delivery quality and productivity | Throughput per paid hour is not service quality |

## Key interpretation notes

### Financial scenario
- Net revenue grows approximately 16.5% from M01 to M12.
- Operating profit grows approximately 7.2% after the net-shipping-revenue formula correction.
- Operating margin moves from approximately 7.59% to 6.99% (−0.61 percentage points); 12-month weighted margin is 7.33%.
- All 12 months are above the proposed 3%–6% reference range. Review scenario calibration; do not remove shipping revenue from the profit bridge.
- These are synthetic scenario values, not event-level results.

### Event-level findings
- Compare February–September average monthly performance with October–December average monthly performance.
- Net revenue rises 4.3%, while average monthly operating profit falls 39.1% and operating margin falls 1.35 percentage points.
- Average delivery operating cost rises 14.8%; on-time delivery falls 7.04 percentage points.
- M01-to-M12 endpoint changes are not a clean trend baseline because January 2025 has a left-boundary effect.

### Paid CAC
- `total_new_customers`: all acquisition sources.
- `paid_first_touch_new_customers`: new customers attributed to paid first touch.
- Paid CAC = paid media spend / paid first-touch new customers.
- Do not divide paid spend by all-source new customers.
- Campaign-level paid customer allocations still require customer-ID uniqueness validation.

### Delivery
- Financial Model delivery cost is a percentage-of-revenue placeholder, not courier payroll.
- Do not divide it by courier hours to infer an hourly wage.
- Pair deliveries per 100 paid hours with on-time rate, success rate, delivery time and cost per delivered order.

## Version note

v0.5.1 contains 17 sheets. The Event-level Monthly sheet provides the 12-month source values for the Event-level Findings formulas. Scenario dashboards and event-level findings represent separate synthetic analytical layers; do not mix their KPIs as if they came from one ledger.
