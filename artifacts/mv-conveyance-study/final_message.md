I ran out of time before writing the study: the submission is only a provisional skeleton, with no costs, designs or completed report.

**What is on disk:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`, containing:
- **`conveyance_study.xlsx`:** every template sheet with its header row, plus a row for each item C01–C07 and each conveyance type. The cost cells, live formulas, take-off, segments, structures and pulling results are not filled in.
- **`conveyance_study_report.md`:** a stub only.

None of the numbers below has been entered in the workbook or checked by code. They are reasoned preliminary findings from the documents.

**Which conveyance types are permitted**
- **Under-slab conduit (UEDB) and direct-buried cable (DBC):** not permitted for any site item. The installation standard (IEDS Rev 3) 4.2, UFC 3-550-01 3-11.3.1 and UFGS 33 71 02 3.7.9 require concrete-encased ductbank for the base's core distribution.
- **Whole-run directional bore (HDD):** not permitted. UFC 3-550-01 3-11.4.1 and IEDS 4.3 allow bores only at roads, parking lots and water crossings.
- **Overhead (OH):** barred inside the congested area and the crane area (IEDS 4.1). It looks permitted and much cheaper only for C06, the gate-house feeder. That is likely about $16/LF of pole line against roughly $100+/LF for concrete-encased ductbank, but it is not yet priced. For the other site items, concrete-encased ductbank would be recommended.
- **C05 (inside MB-1):**
  - Ladder tray is not permitted (UFC 3-520-01 Table 3-1).
  - EMT is not permitted: UFGS 26 20 00 3.1.6.2c bars it from equipment rooms, and no 4 in EMT both clears the jam range (D/d 2.8–3.2) and stays within 40 % fill for cable of 250 kcmil or larger.
  - Enclosed tray is the likely choice: two sets of 250 kcmil, with a short rigid-conduit section through corridor COR-1D, which has only 14 in of space.
  - Rigid conduit is permitted, as two sets of 250 kcmil.

**Cable sizes**
- The 0.5 s fault current requires 250 kcmil or larger on every feeder.
- Preliminary sizes:
  - C01: 2 sets of 500 kcmil. 640 A pickup per settings Rev D; it crosses the boring B-3 area (thermal resistivity column 150).
  - C02: 2 × 500. 2 × 350 gives 559.7 A against a 560 A pickup.
  - C03: 1 × 350.
  - C04, C06 and C07: 1 × 250.
- At the 600 lb/ft sidewall limit, the 36 in riser elbows force mid-run manholes on most runs. Manholes must also be at least 50 ft from paving and 200 ft from the fuel point FP-1.

**Conflicts found in the Government documents**
- **Wage determination:** Modification 5 governs, not the Modification 2 attached as J-3.
- **Area cost factor:** the Government estimate template applies 1.16; the study should use 1.0.
- **Feeder F1 pickup:** the one-line E-001 shows 560 A; settings Rev D gives 640 A and governs.
- **Water line W-12 depth:** C-101 says 72 in to top of pipe; the utility survey gives 56 in and governs.
- **Trees on C-101:** tree T-208 is missing, and protection zones are drawn at 0.8 ft per inch instead of 1 ft per inch.
- **Soil types:** the geotechnical report classes B-7 and B-10 as Type B; the logs make them Type C.
- **Cable sidewall pressure:** the data sheet allows 1,000 lb/ft; the approved submittal limits it to 600 lb/ft.
- **Superseded documents:** RFP Amendment 0001, IEDS Rev 2 and settings Rev C should not be used.
- **UFS data table:** the 2030 row formula references the wrong cell (no effect on this study).

**Assumptions and open points**
- The T-2 telecom ductbank is assumed to be 18 in high.
- Soil thermal resistivity is taken at 3 ft depth.
- The rental trench box (RQ-TBX) is left out of the estimate, since no crew includes it.
- C05: every room boundary along the route is counted as a fire-rated wall.

**To finish the study:**
- Build the routes, pulling calculations, take-off and costs.
- Add the live roll-up formulas.
- Fill in the Register and Findings sheets.
- Write the full report.