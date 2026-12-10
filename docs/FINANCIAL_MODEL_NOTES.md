# Financial Model Notes — PawMarket v0.5.0

## Purpose

The Financial Model is an illustrative 12-month scenario P&L for testing metric definitions, financial bridges and dashboard logic. Every input is synthetic. It is not a real company's financial statement, forecast or finding.

v0.5.0 adds the Event-level Findings sheet. The original scenario P&L and the event-level synthetic dataset remain separate analytical layers.

## Scenario interpretation

The workbook scenario moves from approximately $336.8k to $392.5k in net revenue (+16.5%), while operating margin moves from approximately 5.85% to 5.18% (−0.67 percentage points). These values are workbook calibration inputs, not event-level results.

The refreshed seeded event-level dataset uses seed `20261209`, contains 15 source tables and 257,018 rows, and passes 22/22 QA checks. Q01 and Q12 report only calendar year 2025.

January 2025 has a left-boundary effect: the generated history contains no December 2024 orders that could be delivered in January, while January fixed operating costs are present. M01 is therefore not a clean baseline for an operating trend. Use the average monthly performance in February–September versus October–December:

| Metric | Feb–Sep monthly average | Oct–Dec monthly average | Change |
|---|---:|---:|---:|
| Net revenue | $367,575.90 | $383,516.41 | +4.34% |
| Operating profit | $11,766.28 | $7,168.00 | −39.08% |
| Operating margin | 3.18% | 1.83% | −1.35 pp |
| Delivery operating cost | $42,057.07 | $48,275.28 | +14.79% |
| On-time delivery rate | 85.66% | 78.62% | −7.04 pp |

The endpoint values are $326,317.89 net revenue, $4,401.50 operating profit and 1.35% margin in M01; and $398,922.01 net revenue, $10,923.19 operating profit and 2.74% margin in M12. The apparent endpoint improvement in profit and margin is distorted by the January boundary effect and must not replace the comparable-period conclusion.

Q01 financials are assigned to successful-delivery month. Q12 on-time performance is grouped by dispatch month. The reporting month basis differs between the two outputs and should be stated whenever they are compared.

The scenario P&L and event-level source model remain separate synthetic layers; do not combine their figures as if they were one ledger.

## Revenue definitions

- **Gross merchandise sales:** merchandise value before discounts and merchandise refunds.
- **Net merchandise revenue:** gross merchandise sales less merchandise discounts and merchandise refunds. Excludes shipping revenue and sales tax.
- **Net shipping revenue:** shipping fees charged less shipping refunds.
- **Net revenue:** net merchandise revenue plus net shipping revenue; excludes sales tax.

For event-level reporting, revenue is recognized on successful delivery. Orders are counted by creation date; revenue is assigned to the successful delivery date; delivery operations are assigned by their event timestamps. These monthly counts need not match.

## Profit bridge

1. Net merchandise revenue less COGS = gross profit.
2. Add net shipping revenue to gross profit, then subtract payment processing, packaging, picking, delivery operating costs and incremental compensation = contribution before paid marketing.
3. Contribution before paid marketing less paid acquisition spend = contribution after paid marketing.
4. Contribution after paid marketing less fixed operating costs and CRM direct costs = operating profit. Restockable-return COGS credits reduce COGS in the month of the return event.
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
- Contribution-based ROMI requires contribution allocated to orders credited to a campaign under the selected attribution model. Campaign-level profitability is not included in the refreshed README conclusion until the refreshed campaign outputs are rechecked.

## Reconciliation and limitations

The scenario P&L and event-level dataset are separate synthetic layers. The workbook Metrics Dictionary defines the canonical published metric definitions. The Event-level Findings sheet should reconcile to the 2025-only SQL output and the reproducible `scripts/refresh_findings.py` calculation. The workbook Event-level Findings sheet has not yet been refreshed; do not treat its old event-level values as final. Q01 and Q12 explicitly filter to 2025 so January 2026 deliveries cannot appear as a thirteenth reporting month.

## Open financial treatment questions

- Failed and cancelled orders are excluded from recognized revenue. The current generator can still assign payment, packaging, picking and delivery costs to non-delivered orders. The financial bridge must explicitly define whether and where those costs are recognized.
- Failed orders retain the synthetic `paid` order status, but the current generator does not create an automatic refund for every failed delivery. Do not interpret the resulting cash or customer-liability treatment as a complete accounting model.
- Refunds and restockable-return credits are assigned to event month. Late-arriving events can therefore change a prior delivery cohort's economics; December is right-censored for returns occurring after year-end.
- The generated event history starts in January 2025 and has no December 2024 order pipeline. January 2025 delivery revenue is therefore left-boundary affected and should not be used as an unqualified baseline against later months.
- The scenario workbook's formula-level bridge still needs a direct audit against the approved definition of net revenue (net merchandise revenue plus net shipping revenue); do not assume the scenario model and event-level SQL are already reconciled.
