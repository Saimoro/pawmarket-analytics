# PawMarket Analytics

**Portfolio case study | Junior Product / Data Analyst | Fictional US pet-supplies e-commerce business**

PawMarket is a fictional online retailer of cat and dog supplies. This project investigates weakening quality of growth over a 12-month period. All entities and figures are synthetic.

> **Data disclaimer:** This is an independent learning project. No real company, customer or transaction data is used. The scenario and results are synthetic and must not be interpreted as evidence about a real business.

## Project status

> **Data refresh in progress:** the generator was corrected after an independent audit. Orders are now distributed across the full calendar month instead of days 1–21. The headline event-level figures below describe the previous generated run and must be treated as provisional until the refreshed CSVs and PostgreSQL results are regenerated and reconciled. Do not use the current CAC, ROAS or ROMI values as final.

**Current stage: first event-level data release and SQL analysis**

The project now includes:
- A documented business case and metric definitions.
- A reproducible synthetic source-data generator with a fixed seed.
- 15 linked source tables covering customers, orders, items, deliveries, workforce, marketing, refunds, returns and costs.
- Automated data-quality checks.
- PostgreSQL analysis queries for financial performance, acquisition, retention and delivery.
- A compact linked preview dataset in `data/sample/`.

The current workbook is [PawMarket_Project_Kickoff_v0.5.0.xlsx](PawMarket_Project_Kickoff_v0.5.0.xlsx). Version 0.5.0 adds the **Event-level Findings** sheet. The original monthly P&L and dashboards are scenario prototypes; event-level findings come from the reproducible source tables. These are separate synthetic layers and must not be mixed.

## Key Findings

**The synthetic event-level run shows revenue growth alongside weaker operating profitability.**

The full seed run contains **42,608 orders, 13,788 customers and 104,708 order-item rows** across 12 months.

| Metric | M01 | M12 | Change |
|---|---:|---:|---:|
| Net revenue | $337.1k | $394.2k | **+16.9%** |
| Operating profit | $9.0k | $8.6k | **−4.6%** |
| Operating margin | 2.68% | 2.19% | **−0.49 pp** |
| Delivery operating cost | $36.8k | $49.9k | **+35.5%** |
| Delivery cost / net revenue | 10.9% | 12.7% | **+1.7 pp** |
| In-house share of dispatched deliveries | 31.2% | 95.8% | **+64.6 pp** |
| On-time delivery rate | 88.3% | 77.5% | **−10.7 pp** |
| Courier payroll | $11.7k | $45.4k | **+287.7%** |
| Customer compensation cost | $0.83k | $2.51k | **+202.3%** |

### What explains the margin pressure in this synthetic case?

The main pressure is fulfillment economics during the shift toward in-house delivery:

- The in-house share rises from 31.2% to 95.8% of dispatched deliveries.
- Total delivery operating cost grows faster than revenue, increasing from 10.9% to 12.7% of net revenue.
- On-time delivery falls by 10.7 percentage points.
- Compensation cost roughly triples as late-delivery and service-recovery events become more frequent.

This is a designed synthetic scenario. The delivery transition and service deterioration are associated in the generated data; the result is not real-world causal evidence and should not be generalized beyond this case. Refunds, paid acquisition and fixed costs are included in the financial bridge. Product category is available for descriptive segmentation, but unit COGS is generated at a fixed 48% of selling price, so category-level cost differences are not modeled and product mix cannot currently explain gross-margin movement.

## Business Conclusion

PawMarket is growing in sales, but the quality of that growth is weakening. Net revenue increases by 16.9% between M01 and M12, while operating profit declines by 4.6% and operating margin contracts by 0.49 percentage points. The business processes more revenue but retains less operating profit from it.

The event-level results point to fulfillment as a priority area for investigation. Delivery costs rise faster than revenue, on-time performance deteriorates, and compensation events become more frequent. The expansion of in-house delivery coincides with these changes, but this synthetic analysis does not prove that the delivery model caused the margin decline.

The monthly trend shows that margin improved to roughly 3.8% in August–September, then deteriorated sharply from October: approximately 2.0% in October and 0.8% in November, before recovering to roughly 2.2% in December. Revenue fell by about 3.3% in both October and November. The deterioration therefore begins in October, not as a smooth year-long decline. See Query 12 for the full monthly series.

Delivery-model comparisons already show a material difference. In-house cost per delivered order rose from about $12.43 to $13.66, while third-party remained around $11.00. In-house on-time delivery fell from 84.8% to 76.9%; third-party stayed around 89–92%. The overall on-time decline is partly a mix effect as the delivery share shifts toward in-house, alongside weaker in-house performance. These are descriptive comparisons, not causal estimates.

Paid Search and Paid Social have negative contribution-based ROMI despite ROAS of roughly 2.4–2.9x. Display has the highest attributed ROAS (about 8.4x), but this is not evidence of profitability. Use contribution ROMI and attribution caveats alongside ROAS.

**Recommended decision:** do not treat revenue growth as evidence that the operating model is healthy, and do not expand or reverse the in-house model based on headline figures alone. Review the monthly cost and SLA gap by delivery model, then test operational changes against fully loaded cost per successful delivery, on-time rate, failed-delivery rate and compensation cost.

The immediate objective is to understand the true cost and service quality of each fulfillment model before making a scaling decision. Evaluate proposed changes against both contribution profit and customer experience, not revenue or delivery cost in isolation.

*This recommendation applies to the fictional PawMarket scenario and is a hypothesis for further analysis, not a real-world causal conclusion.*

## Analytical guardrails

- Revenue is recognized on successful delivery (`deliveries.actual_datetime`).
- Orders are counted by order-created date; revenue by successful-delivery date; delivery operations by dispatch/completion dates.
- Sales tax is excluded from revenue.
- Paid CAC uses paid first-touch customers only, not all new customers.
- ROAS is attributed revenue efficiency, not profitability.
- Contribution-based ROMI uses order-level contribution allocated to the selected paid campaign touch.
- Third-party fees and in-house courier payroll are mutually exclusive delivery costs.
- Refunds, physical returns and customer compensation are separate events.
- One-to-many facts are aggregated before joins to prevent fan-out.
- Customers without a successful delivered order have a NULL acquisition date and are excluded from acquisition-cohort analyses.
- The category field supports descriptive product segmentation; category-level COGS economics are not modeled.

## Quick start

Requirements: Python 3.10+.

```bash
pip install -r requirements.txt
python scripts/generate_data.py --output-dir data/generated --seed 20261209
```

The generator writes 15 CSV source tables plus `qa_checks.csv`. The checked-in `data/sample/` files are a small preview for browsing the schema; they are not the full dataset used for the headline findings.

Run the SQL in PostgreSQL after loading the generated CSVs into tables with the same names:

- [sql/schema.sql](sql/schema.sql) — PostgreSQL DDL for all 15 source tables.
- [sql/queries.sql](sql/queries.sql) — 13 commented analytical queries.
- [data/README.md](data/README.md) — table inventory, generation and import notes.
- [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) — business context and scope.
- [docs/WORKBOOK_GUIDE.md](docs/WORKBOOK_GUIDE.md) — workbook sheet map.
- [docs/FINANCIAL_MODEL_NOTES.md](docs/FINANCIAL_MODEL_NOTES.md) — financial definitions and limitations.
- [CHANGELOG.md](CHANGELOG.md) — version history.

## Roadmap

1. Build Finance, Marketing and Logistics pages in Power BI from the validated event-level model.
2. Add category-level unit economics only after category-specific cost assumptions are modeled.
3. Extend delivery analysis with geography and capacity segmentation.
4. Publish dashboard screenshots and refine findings and recommendations.

---

*All companies, customers, transactions and business results in this case are fictional and synthetic.*
