# PawMarket Analytics

**Portfolio case study | Junior Product / Data Analyst | Fictional US pet-supplies e-commerce business**

PawMarket is a fictional online retailer of cat and dog supplies. This project investigates weakening quality of growth over a 12-month period. All entities and figures are synthetic.

> **Data disclaimer:** This is an independent learning project. No real company, customer or transaction data is used. The scenario and results are synthetic and must not be interpreted as evidence about a real business.

## Project status

**Current stage: first event-level data release and SQL analysis**

The project now includes:
- A documented business case and metric definitions.
- A reproducible synthetic source-data generator with a fixed seed.
- 15 linked source tables covering customers, orders, items, deliveries, workforce, marketing, refunds, returns and costs.
- Automated data-quality checks.
- PostgreSQL analysis queries for financial performance, acquisition, retention and delivery.
- A compact linked preview dataset in `data/sample/`.

The current workbook remains [PawMarket_Project_Kickoff_v0.4.3.xlsx](PawMarket_Project_Kickoff_v0.4.3.xlsx). Its monthly P&L is a scenario prototype; the event-level data is a separate detailed synthetic realization and is not claimed to reconcile exactly to every workbook line.

## Key Findings

**The synthetic event-level run shows revenue growth alongside weaker operating profitability.**

The full seed run contains **42,608 orders, 13,788 customers and 104,708 order-item rows** across 12 months.

| Metric | M01 | M12 | Change |
|---|---:|---:|---:|
| Net revenue | $337.1k | $394.2k | **+16.9%** |
| Operating profit | $8.4k | $7.8k | **−7.3%** |
| Operating margin | 2.50% | 1.98% | **−0.52 pp** |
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
- In-house throughput remains broadly flat at **1.84 vs 1.83 delivered orders per paid courier hour**. The data does not support a productivity improvement that offsets the higher operating burden.

This is a designed synthetic scenario. The delivery transition and service deterioration are associated in the generated data; the result is not real-world causal evidence and should not be generalized beyond this case. Other factors, including product mix, refunds, paid acquisition and fixed costs, are included in the analysis rather than assumed away.

## Business Conclusion

PawMarket is growing in sales, but the quality of that growth is weakening. Net revenue increases by 16.9% between M01 and M12, while operating profit declines by 7.3% and operating margin contracts by 0.52 percentage points. The business processes more revenue but retains less operating profit from it.

The event-level results point to fulfillment as a priority area for investigation. Delivery costs rise faster than revenue, on-time performance deteriorates, compensation events become more frequent, and in-house courier throughput remains almost unchanged. The expansion of in-house delivery coincides with these changes, but this synthetic analysis does not prove that the delivery model caused the margin decline.

**Recommended decision:** do not treat revenue growth as evidence that the operating model is healthy, and do not expand or reverse the in-house model based on headline figures alone. First compare in-house and third-party delivery on fully loaded cost per successful delivery, on-time rate, failed-delivery rate and compensation cost. Segment the comparison by month and delivery area, and account for order volume and mix.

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

## Quick start

Requirements: Python 3.10+.

```bash
pip install -r requirements.txt
python scripts/generate_data.py --output-dir data/generated --seed 20261209
```

The generator writes 15 CSV source tables plus `qa_checks.csv`. The checked-in `data/sample/` files are a small preview for browsing the schema; they are not the full dataset used for the headline findings.

Run the SQL in PostgreSQL after loading the generated CSVs into tables with the same names:

- [sql/queries.sql](sql/queries.sql) — 13 commented analytical queries.
- [data/README.md](data/README.md) — table inventory, generation and import notes.
- [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) — business context and scope.
- [docs/WORKBOOK_GUIDE.md](docs/WORKBOOK_GUIDE.md) — workbook sheet map.
- [docs/FINANCIAL_MODEL_NOTES.md](docs/FINANCIAL_MODEL_NOTES.md) — financial definitions and limitations.
- [CHANGELOG.md](CHANGELOG.md) — version history.

## Roadmap

1. Reconcile the event-level model to the workbook P&L and document any remaining differences.
2. Execute and validate the SQL analyses against PostgreSQL.
3. Build Finance, Marketing and Logistics pages in Power BI from validated data.
4. Publish dashboard screenshots and refine findings and recommendations.

---

*All companies, customers, transactions and business results in this case are fictional and synthetic.*
