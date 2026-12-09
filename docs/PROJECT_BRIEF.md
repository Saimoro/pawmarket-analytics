# PawMarket — Project Brief

**Current workbook version:** v0.4.3  
**Stage:** analytical design, scenario P&L and dashboard prototyping  
**Kickoff:** 2026-11-16  
**Target completion:** provisional; dependent on source-data validation and analysis

## Objective

Investigate why a fictional US pet-supplies e-commerce business experiences weakening operating efficiency over 12 months. Produce a transparent, reproducible analysis and practical management recommendations.

## Conventions

- Analyst: Junior Product / Data Analyst
- Audience: business owner and functional managers
- Currency: USD
- Period: 12 relative months (M01–M12)
- Data: entirely synthetic
- Exact calendar dates and reporting timezone: to be fixed before event-level generation

## Business model

Online retail of cat and dog products across food, litter, treats, toys and accessories. Repeat purchasing is part of the model, but its behavior and economics must be measured rather than assumed.

## Current scenario signal

The illustrative workbook P&L represents **weakening quality of growth, not falling revenue**. From M01 to M12, net revenue rises by approximately 16.5%, operating profit rises by approximately 3.2%, and operating margin contracts by approximately 0.67 percentage points.

The operating-margin reference is 3%–6%. M03 is approximately 6.02%, slightly above the upper reference; the other 11 months are within the band. The range is a diagnostic reference, not a constraint that every month must satisfy.

These are scenario inputs, not findings from event-level analysis.

## Business context and investigation paths

The business initially uses mixed fulfillment: third-party delivery partners plus in-house couriers. Management decides to terminate third-party contracts and move to fully in-house delivery. The case investigates possible effects on delivery fees, courier payroll, capacity, paid hours, delivery time, on-time performance, failed attempts, complaints, compensation, cancellations, repeat behavior and contribution per order.

This decision is a candidate explanation, not proof of causation. Other explanations include seasonality, customer and product mix, acquisition efficiency, discounts, refunds and concurrent operating changes. Exact intervention timing and hidden data-generation logic remain private.

## Core questions

1. When did operating efficiency begin to weaken, and which metrics moved first?
2. Are changes associated with acquisition efficiency, order frequency, basket size, discounts, refunds, product mix or costs?
3. Which paid channels and campaigns deliver customers and attributed revenue at acceptable economics?
4. Are repeat purchase and customer cohorts changing at comparable cohort ages?
5. Did delivery costs, capacity or service levels change around the fulfillment decision?
6. Which actions have the strongest evidence, and what are the limitations?

## Methodology rules

- Define numerator, denominator, grain, window and exclusions for every metric.
- Recognize merchandise and shipping revenue on successful delivery; report orders by order-created date and delivery operations by delivery-completion date.
- Distinguish ROAS from contribution-based ROMI.
- Separate all-source total_new_customers from paid_first_touch_new_customers.
- Paid CAC uses paid first-touch customers only; CRM and organic customers are excluded.
- Keep third-party fees and in-house payroll separate at source level.
- Keep refunds, physical returns and incremental compensation separate.
- Aggregate one-to-many facts before joining.
- Compare cohorts at equal ages and exclude immature windows.
- Reconcile order-level and finance-level totals.
- Mark assumptions, limitations and causal uncertainty.

## Current workbook scope

The v0.4.3 workbook includes project control sheets, data dictionary/model, metrics dictionary, a 12-month scenario P&L, editable assumptions, monthly/campaign/delivery starter inputs, and executive/marketing/delivery dashboard prototypes. v0.4.3 is documented as a visual-formatting revision; no change to formulas or business logic is claimed.

Starter inputs are illustrative, not validated event-level records. Dashboards must be rebuilt from validated sources before final findings are reported.

## Out of scope for this iteration

Live integrations, real customer data, production forecasting and unsupported causal claims.

## Next stage

1. Finalize source grains, event timestamps, status rules and reporting calendar.
2. Generate linked synthetic source records using a reproducible seed.
3. Validate keys, timestamps, statuses and monetary reconciliation.
4. Rebuild monthly, campaign and delivery aggregates from source records.
5. Analyze findings, recommendations and limitations.

**Status:** analytical design and scenario model only. No root cause or management recommendation has been validated.