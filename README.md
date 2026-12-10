# PawMarket Analytics

**Portfolio case study | Junior Product / Data Analyst | Fictional US pet-supplies e-commerce business**

PawMarket is a fictional online retailer of cat and dog supplies. This project investigates weakening quality of growth over a 12-month period. All entities and figures are synthetic.

> **Data disclaimer:** This is an independent learning project. No real company, customer or transaction data is used. The scenario and results are synthetic and must not be interpreted as evidence about a real business.

## Project status

> **2025 event-level refresh completed and SQL validated:** the full-calendar-month generator was rerun with seed `20261209`. The output contains 15 linked source tables and 257,018 rows; all 22 data-quality checks pass. GitHub Actions loads the generated tables into PostgreSQL 16.2 and successfully executes all 13 analytical queries. Q01 and Q12 are restricted to calendar year 2025. The reproducible calculation is in `scripts/refresh_findings.py`.

**Current stage: first event-level data release and SQL analysis**

The project includes:
- A documented business case and metric definitions.
- A reproducible synthetic source-data generator with a fixed seed.
- 15 linked source tables covering customers, orders, items, deliveries, workforce, marketing, refunds, returns and costs.
- Automated data-quality checks.
- PostgreSQL analysis queries for financial performance, acquisition, retention and delivery.
- A compact linked preview dataset in `data/sample/`.

The workbook [PawMarket_Project_Kickoff_v0.5.0.xlsx](PawMarket_Project_Kickoff_v0.5.0.xlsx) contains the original scenario P&L and dashboards plus an Event-level Findings sheet. The scenario model and event-level source model are separate synthetic layers and must not be mixed. **The workbook's Event-level Findings sheet still needs to be refreshed against the calculations below.**

## Key Findings

**The event-level results show weakening quality of growth in the comparable periods.**

The appropriate comparison is the average monthly result across February–September versus October–December 2025. It avoids using January 2025 as the baseline because the generated dataset has no December 2024 orders that could be delivered in January, while January fixed costs are present.

| Metric | Feb–Sep monthly average | Oct–Dec monthly average | Change |
|---|---:|---:|---:|
| Net revenue | $367.6k | $383.5k | **+4.3%** |
| Operating profit | $11.8k | $7.2k | **−39.1%** |
| Operating margin | 3.18% | 1.83% | **−1.35 pp** |
| Delivery operating cost | $42.1k | $48.3k | **+14.8%** |
| On-time delivery rate | 85.66% | 78.62% | **−7.04 pp** |

Revenue increased between the comparable periods, but average monthly operating profit fell and operating margin contracted. At the same time, average delivery operating cost rose while on-time performance weakened. This is consistent with a deterioration in fulfillment economics and service quality, but it does not by itself prove that the delivery-model change caused the financial movement.

**Endpoint values are shown for traceability, not as the main trend comparison.** Q01, restricted to calendar year 2025, reports:

| Metric | M01 | M12 | Endpoint change |
|---|---:|---:|---:|
| Net revenue | $326.3k | $398.9k | +22.2% |
| Operating profit | $4.4k | $10.9k | +148.2% |
| Operating margin | 1.35% | 2.74% | +1.39 pp |
| Delivery operating cost | $36.7k | $49.8k | +35.8% |

The M01-to-M12 profit and margin changes are not reliable summaries of the full-year trend. January's missing pre-period delivery pipeline depresses its baseline, and the monthly path is not smooth: operating profit reaches $1.4k in November before rising to $10.9k in December.

Q12 reports on-time delivery by **dispatch month**. The rate moves from 88.26% in M01 to 77.56% in M12, a 10.69 percentage-point decline. Its month basis is dispatch date, whereas Q01 revenue is assigned to successful-delivery month.

The refreshed dataset also contains deliveries in January 2026. Q01 and Q12 explicitly exclude dates outside 2025 so the 13th month cannot be mistaken for M12.

## Business Conclusion

The strongest supported conclusion is not that revenue declined. Revenue grew by 4.3% between the comparable periods, while average monthly operating profit declined by 39.1% and operating margin fell by 1.35 percentage points. Delivery operating cost rose by 14.8% and on-time performance fell by 7.04 percentage points.

The next analytical step is to explain the change through the monthly financial bridge and delivery-model segmentation. The association between higher delivery cost, weaker on-time performance and the in-house delivery mix is a useful investigation lead, not proof of causation. Product/customer mix, returns, compensation, marketing and fixed costs remain relevant alternative contributors.

Campaign profitability is not included in the conclusion until refreshed campaign-level ROAS and contribution-ROMI outputs are rechecked. ROAS measures attributed revenue efficiency, not profitability.

*All companies, customers, transactions and business results in this case are fictional and synthetic.*

## Analytical guardrails

- Revenue is recognized on successful delivery (`deliveries.actual_datetime`).
- Orders are counted by order-created date; revenue by successful-delivery date; delivery operations by their event timestamps.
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
python scripts/refresh_findings.py
```

The generator writes 15 CSV source tables plus `qa_checks.csv`. The findings refresh writes `artifacts/findings_2025.json`, including monthly Q01/Q12 metrics and the comparable-period averages. The checked-in `data/sample/` files are a small preview for browsing the schema; they are not the full dataset used for the headline findings.

Run the SQL in PostgreSQL after loading the generated CSVs into tables with the same names:

- [sql/schema.sql](sql/schema.sql) — PostgreSQL DDL for all 15 source tables.
- [sql/queries.sql](sql/queries.sql) — 13 commented analytical queries.
- [data/README.md](data/README.md) — table inventory, generation and import notes.
- [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) — business context and scope.
- [docs/WORKBOOK_GUIDE.md](docs/WORKBOOK_GUIDE.md) — workbook sheet map.
- [docs/FINANCIAL_MODEL_NOTES.md](docs/FINANCIAL_MODEL_NOTES.md) — financial definitions and limitations.
- [CHANGELOG.md](CHANGELOG.md) — version history.

## Roadmap

1. Refresh the workbook Event-level Findings sheet and reconcile its figures to the 2025 event-level calculation.
2. Recheck campaign-level ROAS and contribution-based ROMI on the refreshed data.
3. Build Finance, Marketing and Logistics pages in Power BI from the validated event-level model.
4. Extend delivery analysis with geography and capacity segmentation.

---

*All companies, customers, transactions and business results in this case are fictional and synthetic.*
