# Financial Model Notes — PawMarket v0.5.0

## Purpose

The Financial Model is an illustrative 12-month scenario P&L for testing metric definitions, financial bridges and dashboard logic. Every input is synthetic. It is not a real company's financial statement, forecast or finding.

v0.5.0 adds the Event-level Findings sheet. The original scenario P&L and the event-level synthetic dataset remain separate analytical layers.

## Scenario interpretation

The workbook scenario moves from approximately $336.8k to $392.5k in net revenue (+16.5%), while operating margin moves from approximately 5.85% to 5.18% (−0.67 percentage points). These values are workbook calibration inputs.

The refreshed seeded event-level dataset is generated across full calendar months. Its 2025-only Q01 output reports approximately $326.3k net revenue and $4.4k operating profit in M01, versus $398.9k net revenue and $10.9k operating profit in M12; operating margin is approximately 1.35% and 2.74%, respectively. These endpoint values are not a reliable year-long trend comparison: January 2025 has a left-boundary effect because the dataset contains no December 2024 orders that could be delivered in January, while full-month fixed costs are present. Use February–September versus October–December monthly averages for the operating narrative. The scenario P&L and event-level source model remain separate synthetic layers; do not combine their figures as if they were one ledger.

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

The scenario P&L and event-level dataset are separate synthetic layers. The workbook Metrics Dictionary defines the canonical published metric definitions. The Event-level Findings sheet presents those metrics, and SQL is the executable implementation that must reconcile to the workbook. The workbook Event-level Findings sheet still requires a refresh against the regenerated 2025-only SQL output. Until that reconciliation is completed, do not treat the workbook's current event-level values as final. Q01 and Q12 explicitly filter to 2025 so January 2026 deliveries cannot appear as a thirteenth reporting month. Do not describe scenario values as event-level results or vice versa.

## Open financial treatment questions

- Failed and cancelled orders are excluded from recognized revenue. The current generator can still assign payment, packaging, picking and delivery costs to non-delivered orders. The financial bridge must explicitly define whether and where those costs are recognized.
- Failed orders retain the synthetic `paid` order status, but the current generator does not create an automatic refund for every failed delivery. Do not interpret the resulting cash or customer-liability treatment as a complete accounting model.
- Refunds and restockable-return credits are assigned to event month. Late-arriving events can therefore change a prior delivery cohort's economics; December is right-censored for returns occurring after year-end.
- The generated event history starts in January 2025 and has no December 2024 order pipeline. January 2025 delivery revenue is therefore left-boundary affected and should not be used as an unqualified baseline against later months.
