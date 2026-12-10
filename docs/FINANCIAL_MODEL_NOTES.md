# Financial Model Notes — PawMarket v0.5.0

## Purpose

The Financial Model is an illustrative 12-month scenario P&L for testing metric definitions, financial bridges and dashboard logic. Every input is synthetic. It is not a real company's financial statement, forecast or finding.

v0.5.0 adds the Event-level Findings sheet. The original scenario P&L and the event-level synthetic dataset remain separate analytical layers.

## Scenario interpretation

The workbook scenario moves from approximately $336.8k to $392.5k in net revenue (+16.5%), while operating margin moves from approximately 5.85% to 5.18% (−0.67 percentage points). These values are workbook calibration inputs.

A separate seeded event-level dataset has now been generated for SQL practice. Its first run produces approximately +16.9% net revenue growth, −4.6% operating-profit growth and −0.49 percentage points of operating-margin movement. The detailed source model is not yet reconciled line by line to the workbook P&L; do not combine the two sets of figures as if they were one ledger.

## Revenue definitions

- **Gross merchandise sales:** merchandise value before discounts and merchandise refunds.
- **Net merchandise revenue:** gross merchandise sales less merchandise discounts and merchandise refunds. Excludes shipping revenue and sales tax.
- **Net shipping revenue:** shipping fees charged less shipping refunds.
- **Net revenue:** net merchandise revenue plus net shipping revenue; excludes sales tax.

For event-level reporting, revenue is recognized on successful delivery. Orders are counted by creation date; revenue is assigned to the successful delivery date; delivery operations are assigned to delivery-completion date. These monthly counts need not match.

## Profit bridge

1. Net merchandise revenue less COGS = gross profit.
2. Add net shipping revenue to gross profit, then subtract payment processing, packaging, picking, delivery operating costs and incremental compensation = contribution before paid marketing.
3. Contribution before paid marketing less paid acquisition spend = contribution after paid marketing.
4. Contribution after paid marketing less fixed operating costs and CRM direct costs, plus restockable-return COGS credits, = operating profit.
5. Operating margin = operating profit / total net revenue.

## Delivery cost

Delivery operating cost in the workbook is a percentage-of-revenue placeholder. In the event-level source model, reconstruct it from third-party fees, other direct delivery costs and in-house courier payroll. Do not count third-party fees and in-house payroll against the same delivery. Courier payroll is excluded from fixed costs.

## Refunds, returns and compensation

- Refunds reduce the appropriate merchandise or shipping revenue component.
- Returns are physical returned items. Restockable returned units generate a COGS credit in the month of the return event.
- Incremental compensation is a separate customer-recovery cost.
- Avoid double counting discounts, refunds or replacement COGS.

## Paid acquisition and CRM

- `total_new_customers`: distinct new customers from all acquisition sources.
- `paid_first_touch_new_customers`: distinct new customers assigned to paid first touch.
- Paid new-customer CAC = paid media spend / paid first-touch new customers.
- CRM and organic acquisition are excluded from paid CAC.
- ROAS is attributed net revenue / campaign spend; it is not a profit metric.
- Contribution-based ROMI requires contribution allocated to orders credited to a campaign under the selected attribution model.

## Reconciliation and limitations

The scenario P&L and event-level dataset are separate synthetic layers. The workbook Metrics Dictionary defines the canonical published metric definitions. The Event-level Findings sheet presents those metrics, and SQL is the executable implementation that must reconcile to the workbook. The current workbook values still require an update to include CRM direct costs and restockable-return COGS credits consistently. Do not describe scenario values as event-level results or vice versa.

## Open financial treatment questions

- Failed and cancelled orders are excluded from recognized revenue. The current generator can still assign payment, packaging, picking and delivery costs to non-delivered orders. The financial bridge must explicitly define whether and where those costs are recognized.
- Failed orders retain the synthetic `paid` order status, but the current generator does not create an automatic refund for every failed delivery. Do not interpret the resulting cash or customer-liability treatment as a complete accounting model.
- Refunds and restockable-return credits are assigned to event month. Late-arriving events can therefore change a prior delivery cohort's economics; December is right-censored for returns occurring after year-end.
