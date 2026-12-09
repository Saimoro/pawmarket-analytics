# Changelog

## Repository documentation refresh — 2026-12-09

- Reworked README to distinguish completed design work, the existing scenario workbook and implementation tasks that have not started.
- Added an explicit Key Findings status so scenario calibration values cannot be mistaken for validated analytical results.
- Aligned the Project Brief and Financial Model Notes with workbook v0.4.3.
- Expanded the synthetic-data generation contract, including event chronology, delivery-cost separation, attribution and reconciliation requirements.
- No event-level data, generator, SQL queries or Power BI report are claimed as completed in this documentation update.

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
