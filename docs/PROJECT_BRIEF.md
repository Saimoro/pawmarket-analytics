# PawMarket — Project Brief

**Current workbook version:** v0.5.0  
**Stage:** first event-level synthetic data release and SQL analysis  
**Kickoff:** 2026-11-16  
**Target completion:** provisional; dependent on SQL validation and dashboard work

## Objective

Investigate why a fictional US pet-supplies e-commerce business experiences weakening operating efficiency over 12 months. Produce a transparent, reproducible analysis and practical management recommendations.

## Conventions

- Analyst: Junior Product / Data Analyst
- Audience: business owner and functional managers
- Currency: USD
- Period: 12 relative months (M01–M12; generated as Jan–Dec 2025)
- Data: entirely synthetic
- Reporting timestamps: UTC in the generated files

## Business model

Online retail of cat and dog products across food, litter, treats, toys and accessories. Repeat purchasing is part of the model, but its behavior and economics must be measured rather than assumed.

## Event-level scenario signal

> **Refresh required:** the current summary figures below are from the prior generator window, which limited order creation to the first 21 days of each month. The generator has since been corrected to cover the full calendar month. Treat the figures as provisional until the refreshed data and SQL results are recalculated.

The seeded event-level dataset contains 42,608 orders and 13,788 customers. In the generated run, net revenue increases by approximately 16.9%, while operating profit falls by approximately 4.6% and operating margin contracts by approximately 0.49 percentage points.

The in-house share of dispatched deliveries rises from approximately 31% to 96%. Over the same period, on-time delivery falls by approximately 10.7 percentage points and delivery operating cost grows faster than revenue.

These are results from a synthetic scenario, not observations from a real business. They are intended to support analysis practice, not to establish a real-world causal effect.

## Core questions

1. When did operating efficiency begin to weaken, and which metrics moved first?
2. Are changes associated with acquisition efficiency, order frequency, basket size, discounts, refunds, product mix or costs?
3. Which paid channels and campaigns deliver customers and attributed revenue at acceptable economics?
4. Are repeat purchase and customer cohorts changing at comparable cohort ages?
5. Did delivery costs, capacity or service levels change around the fulfillment decision?
6. Which actions have the strongest evidence, and what are the limitations?

## Methodology rules

- Define numerator, denominator, grain, window and exclusions for every metric.
- Recognize merchandise and shipping revenue on successful delivery; report orders by order-created date and delivery operations by their event dates.
- Distinguish ROAS from contribution-based ROMI.
- Separate all-source new customers from paid first-touch new customers.
- Paid CAC uses paid first-touch customers only; CRM and organic acquisition are excluded.
- Keep third-party fees and in-house courier payroll separate at source level.
- Keep refunds, physical returns and incremental compensation separate.
- Aggregate one-to-many facts before joining.
- Compare cohorts at equal ages and exclude immature windows.
- Reconcile order-level and finance-level totals.
- Mark assumptions, limitations and causal uncertainty.

## Current deliverables

- Workbook v0.5.0 with project controls, data model, metric definitions, scenario P&L, dashboard prototypes and the Event-level Findings sheet.
- Reproducible generator at `scripts/generate_data.py`.
- Fifteen linked source tables plus automated QA checks.
- Compact sample CSVs in `data/sample/`.
- Thirteen PostgreSQL queries in `sql/queries.sql`.

The workbook Metrics Dictionary is the canonical definition for published project metrics; SQL is the executable implementation and must reconcile to it. The scenario model and event-level synthetic dataset remain distinct analytical layers; do not combine their figures without an explicit reconciliation.

## Next stage

1. Update the workbook Event-level Findings formulas and monthly trend visualization to match the reviewed SQL financial bridge.
2. Validate refreshed generator output and SQL results in PostgreSQL.
3. Build Finance, Marketing and Logistics pages in Power BI from validated definitions.
4. Publish dashboard screenshots, supported findings and limitations.

**Status:** event-level synthetic data and SQL are available; Power BI and final recommendations remain in progress.
