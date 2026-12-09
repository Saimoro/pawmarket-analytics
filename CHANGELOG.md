# Changelog

## Event-level data and SQL release — 2026-12-09

- Added a reproducible seeded synthetic data generator for 15 linked source tables.
- Added a compact sample CSV preview for every source table under `data/sample/`.
- Added automated QA checks for keys, relationships, delivery states and cost exclusivity.
- Added 12 PostgreSQL analytical queries covering financial performance, CAC, ROAS, contribution ROMI, cohorts, retention, delivery SLA, courier productivity and compensation.
- Replaced the README's roadmap-only description with the current project status and a clearly labeled synthetic Key Findings section.
- Clarified that event-level figures are a separate detailed synthetic realization and are not yet reconciled line by line to workbook v0.4.3.
- Power BI implementation and final recommendations remain in progress.

## Repository documentation refresh — 2026-12-09

- Reworked README to distinguish completed design work, the existing scenario workbook and implementation tasks that had not started.
- Added an explicit Key Findings status so scenario calibration values cannot be mistaken for validated analytical results.
- Aligned the Project Brief and Financial Model Notes with workbook v0.4.3.
- Expanded the synthetic-data generation contract, including event chronology, delivery-cost separation, attribution and reconciliation requirements.

## v0.4.3 — Workbook visual-formatting revision

- Published the revised workbook as `PawMarket_Project_Kickoff_v0.4.3.xlsx`.
- Updated the repository documentation to identify v0.4.3 as the current workbook version.
- This release is documented as a visual-formatting revision; no changes to formulas, source data or business logic are asserted here.

## v0.4.2 — Scenario and acquisition audit

- Clarified that the P&L represents weakening quality of growth rather than revenue contraction.
- Added trend checks comparing net revenue growth, operating-profit growth and operating-margin movement.
- Separated all-source `total_new_customers` from paid `paid_first_touch_new_customers`.
- Added formula-driven monthly paid CAC using paid first-touch customers.
- Documented that delivery cost is a percentage-of-revenue placeholder, not courier payroll.
- Documented the delivery throughput false lead and the need to pair productivity with service-quality measures.
- Marked scenario P&L work complete while keeping source-level reconstruction open.
- Added a provisional Month 3 target roadmap.

## v0.4.1 — Input-sheet repair

- Repaired oversized merged ranges on Marketing Inputs and Delivery Inputs.
- Restored readable input tables and retained existing data, formulas and dashboard structure.
