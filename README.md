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

**The refreshed 2025 event-level run must be interpreted with a January boundary caveat.**

The updated generator now creates orders throughout each calendar month. The first generated month still has a left-boundary effect: there are no December 2024 orders available to produce January 2025 deliveries, while January fixed operating costs are present. Therefore M01 is not a clean baseline for comparing the business with M12.

The refreshed Q01 calculation, restricted to calendar year 2025, reports the following endpoint values:

| Metric | M01 | M12 | Change |
|---|---:|---:|---:|
| Net revenue | $326.3k | $398.9k | **+22.2%** |
| Operating profit | $4.4k | $10.9k | **+148%** |
| Operating margin | 1.35% | 2.74% | **+1.39 pp** |

These endpoint deltas are arithmetic comparisons, not a reliable summary of the underlying operating trend. In particular, the unusually low M01 result is affected by the missing pre-period delivery pipeline. Do not use the M01-to-M12 profit or margin change as evidence that profitability improved over the year.

**Use comparable periods for the business narrative.** The next valid comparison is the average monthly performance across February–September versus October–December 2025. That comparison must be calculated from the year-filtered Q01/Q12 output before making a claim about deterioration, recovery or the causes of margin movement. Until that calculation is documented, the project does not claim a definitive full-year direction for operating margin.

The refreshed dataset also creates deliveries in January 2026. Q01 and Q12 explicitly exclude dates outside 2025 so that the reporting year remains consistent and the 13th month cannot be mistaken for M12.

## Business Conclusion

The refreshed event-level dataset is not yet ready for a definitive year-over-year narrative. The January boundary effect makes M01 an unsuitable baseline, and the previous README statements about a −4.6% operating-profit change and −0.49 percentage-point margin movement are superseded.

The analysis should focus on comparable full months. Calculate February–September averages and compare them with October–December averages for net revenue, operating profit, operating margin, delivery cost and on-time performance. Then inspect the monthly bridge to identify which cost or revenue components explain any observed change. Until those figures are recalculated from the refreshed 2025-only SQL output, avoid claiming that fulfillment caused a margin decline or that the business experienced a smooth year-long trend.

Paid Search and Paid Social previously showed negative contribution-based ROMI despite positive ROAS. That conclusion should be retained only after the refreshed campaign-level outputs are rechecked; ROAS measures attributed revenue efficiency, not profitability.

*All companies, customers, transactions and business results in this case are fictional and synthetic.*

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
