# Changelog

## v0.5.1 — 2025 findings refresh and financial bridge correction — 2026-12-10

- Refreshed the Event-level Findings sheet using the validated 2025 Q01/Q12 output and comparable-period averages.
- Added an Event-level Monthly sheet with all 12 months of net revenue, operating profit, margin, delivery operating cost and on-time delivery.
- Replaced the M01-to-M12 trend narrative with February–September versus October–December monthly averages: net revenue +4.3%, operating profit −39.1%, operating margin −1.35 pp, delivery operating cost +14.8% and on-time delivery −7.04 pp.
- Corrected Financial Model contribution before paid marketing (B31:M31) to include net shipping revenue. The previous formula omitted shipping revenue from contribution and understated scenario operating profit.
- Recalculated scenario outputs: operating margin is 7.59% in M01, 6.99% in M12 and 7.33% weighted for the year. All 12 months are above the proposed 3%–6% reference range; the range is a calibration note, not a reason to omit revenue.
- Updated workbook guide, README and financial model notes to distinguish the scenario model from the event-level source results.

## 2025 reporting-window and boundary-effect remediation — 2026-12-10

- Restricted Query 01 and Query 12 output to calendar year 2025, excluding January 2026 as a thirteenth reporting month.
- Added `scripts/refresh_findings.py` to reproduce the Q01 financial bridge and Q12 dispatch-month SLA metrics from the canonical seeded generator.
- Added a CI workflow that runs generator tests, generates the full seed dataset, loads all 15 tables into PostgreSQL 16.2, executes all 13 SQL queries and archives the findings JSON plus SQL output.
- Regenerated the seed `20261209` dataset: 15 source tables, 257,018 rows and 22/22 QA checks passing.
- Replaced the provisional trend narrative with the comparable-period results: February–September versus October–December monthly averages show net revenue +4.3%, operating profit −39.1%, operating margin −1.35 pp, delivery operating cost +14.8% and on-time delivery −7.04 pp.
- Documented the January 2025 left-boundary effect and the different month bases used by Q01 (successful delivery) and Q12 (dispatch).
- Marked the workbook Event-level Findings reconciliation as still pending; the workbook itself has not yet been refreshed against the regenerated dataset.

## Audit remediation — generator reliability and calendar coverage — 2026-12-10

- Fixed the generator's multiline QA error message, which caused a Python syntax error.
- Changed order creation from days 1–21 to the full calendar month so order opportunities and daily campaign/CRM activity use a consistent calendar window.
- Added a QA check that verifies generated orders reach the first and last calendar day of every month.
- Added unittest smoke tests and a GitHub Actions workflow for generator validation and CLI execution.
- Clarified that workbook metric definitions are canonical and SQL must reconcile to them.
- Marked existing event-level headline figures provisional until the full-month dataset is regenerated and all financial metrics are recalculated.

## v0.5.0 — Event-level analysis and reconciliation — 2026-12-10

- Corrected the event-level operating-profit bridge to include restockable-return COGS credits and CRM direct costs, matching the reviewed SQL definition.
- Added the Event-level Findings sheet to the workbook; its figures now require refresh against the full-calendar-month 2025 run.
- Fixed customer acquisition dates: customers without a successful delivered order now have NULL acquired_at, not an artificial 2025-12-31 date.
- Rounded stored order and item currency fields to cents.
- Added sql/schema.sql with DDL for all 15 source tables and analytical indexes.
- Updated SQL setup instructions to load the schema and run ANALYZE.
- Updated active project documentation to workbook v0.5.0 and corrected the query count to 13.
- Clarified that product category supports descriptive segmentation only; category-specific COGS is not modeled.
- Clarified the public synthetic scenario assumptions and removed claims that conflict with generated delivery/payroll behavior.

## Event-level data and SQL release — 2026-12-09

- Added a reproducible seeded synthetic data generator for 15 linked source tables.
- Added a compact sample CSV preview for every source table under data/sample/.
- Added automated QA checks for keys, relationships, delivery states and cost exclusivity.
- Added 13 PostgreSQL analytical queries covering financial performance, CAC, ROAS, contribution ROMI, cohorts, retention, delivery SLA, courier productivity and compensation.
- Replaced the README's roadmap-only description with the current project status and a clearly labeled synthetic Key Findings section.
- Power BI implementation and final recommendations remain in progress.

## v0.4.3 — Workbook visual-formatting revision

- Published the revised workbook as PawMarket_Project_Kickoff_v0.4.3.xlsx.
- Updated the repository documentation to identify v0.4.3 as the current workbook version.
- This release is documented as a visual-formatting revision; no changes to formulas, source data or business logic are asserted here.

## v0.4.2 — Scenario and acquisition audit

- Clarified that the P&L represents weakening quality of growth rather than revenue contraction.
- Added trend checks comparing net revenue growth, operating-profit growth and operating-margin movement.
- Separated all-source total_new_customers from paid paid_first_touch_new_customers.
- Added formula-driven monthly paid CAC using paid first-touch customers.
- Documented that delivery cost is a percentage-of-revenue placeholder, not courier payroll.
- Documented the delivery throughput false lead and the need to pair productivity with service-quality measures.
- Marked scenario P&L work complete while keeping source-level reconstruction open.
- Added a provisional Month 3 target roadmap.

## v0.4.1 — Input-sheet repair

- Repaired oversized merged ranges on Marketing Inputs and Delivery Inputs.
- Restored readable input tables and retained existing data, formulas and dashboard structure.
