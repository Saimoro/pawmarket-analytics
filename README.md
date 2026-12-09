# PawMarket Analytics

**Portfolio case study | Junior Product / Data Analyst | Fictional US pet-supplies e-commerce business**

PawMarket is a fictional online retailer of cat and dog supplies. This project investigates weakening quality of growth over a 12-month period. All entities and figures are synthetic.

> **Data disclaimer:** This is an independent learning project. Scenario inputs are illustrative and are not observed company results or commercial client work.

## Project status

**Current stage: analytical design and scenario prototype**

**Current workbook:** [PawMarket_Project_Kickoff_v0.4.3.xlsx](PawMarket_Project_Kickoff_v0.4.3.xlsx)

The project has a documented business case, metric definitions, relational source-data design, a 12-month illustrative P&L, starter marketing/delivery inputs and three dashboard prototypes. The next major milestone is a reproducible event-level data pipeline.

| Deliverable | Status |
|---|---|
| Business brief and analytical questions | Documented |
| Workbook scenario model and dashboard prototypes | Available in v0.4.3 |
| Source table design and metric guardrails | Documented |
| Event-level synthetic CSV data | Not generated |
| Python data generator and automated QA | Not implemented |
| SQL analysis queries | Not implemented |
| Power BI report built from validated source data | Not implemented |
| Evidence-based key findings and recommendations | Pending analysis |

## Scenario signal (not a finding)

The current illustrative P&L represents **weakening quality of growth, not revenue contraction**:

- Net revenue increases by approximately **16.5%** from M01 to M12.
- Operating profit increases by approximately **3.2%**.
- Operating margin contracts by approximately **0.67 percentage points** (about 5.85% to 5.18%).

These figures describe the workbook scenario only. They do not establish why the margin changed.

## Business context

Management decides to move from mixed fulfillment (third-party delivery partners plus in-house couriers) to fully in-house delivery. The case investigates whether this decision affected cost, capacity and service quality.

The delivery change is a **hypothesis to test**, not a pre-confirmed root cause. Other possible explanations include seasonality, customer and product mix, acquisition efficiency, discounts, refunds and concurrent operating changes. Exact intervention timing and private data-generation logic are intentionally excluded from public documentation.

## Analytical guardrails

- total_new_customers includes customers from all acquisition sources.
- paid_first_touch_new_customers is the denominator for paid new-customer CAC.
- ROAS measures attributed revenue efficiency; it does not prove profitability.
- Contribution-based ROMI requires contribution assigned to campaign-attributed orders under a documented attribution model.
- Keep third-party delivery fees and in-house courier payroll separate; never charge both to the same delivery.
- Keep refunds, physical returns and incremental customer compensation distinct.
- Recognize merchandise and shipping revenue on the documented successful-delivery basis; orders, revenue and delivery counts may fall into different reporting months.
- Aggregate one-to-many facts before joining to prevent fan-out.
- Treat causal explanations as hypotheses until supported by validated source data.

## Repository structure

- [docs/PROJECT_BRIEF.md](docs/PROJECT_BRIEF.md) — business context, questions and scope
- [docs/WORKBOOK_GUIDE.md](docs/WORKBOOK_GUIDE.md) — workbook sheet map and usage notes
- [docs/FINANCIAL_MODEL_NOTES.md](docs/FINANCIAL_MODEL_NOTES.md) — financial definitions and scenario limitations
- [docs/METHODOLOGY.md](docs/METHODOLOGY.md) — grains, joins, QA and causal guardrails
- [data/README.md](data/README.md) — source-data generation plan and dataset conventions
- [CHANGELOG.md](CHANGELOG.md) — version history
- [PawMarket_Project_Kickoff_v0.4.3.xlsx](PawMarket_Project_Kickoff_v0.4.3.xlsx) — current workbook

## Key findings

**Pending.** No event-level source data has been generated or analyzed yet. The scenario-level revenue and margin movements above are calibration inputs, not analytical findings. Root causes, delivery effects, campaign performance and recommendations will be reported only after data generation, QA, reconciliation and analysis.

## Roadmap

1. Finalize source grains, event timestamps, status rules and financial definitions.
2. Build a seeded, reproducible Python generator for linked synthetic source tables.
3. Validate primary/foreign keys, event chronology, business rules and financial reconciliation.
4. Write and execute SQL analyses for financial performance, acquisition, retention and delivery.
5. Build Power BI pages from validated source data.
6. Publish findings with evidence, limitations and practical recommendations.

The schedule is not presented as a fixed 2–3 day promise. Data design, validation and analysis must be completed before results can be reported credibly.

---

*All companies, customers, transactions and business results in this case are fictional and synthetic. No real personal data is used.*