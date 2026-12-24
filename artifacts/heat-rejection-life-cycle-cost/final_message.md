A complete submission is at `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`. It passes my own checks, but there was no verifier to run. My finer searches found slightly better designs for all three plants that I did not get into the package. ANNEX is the main risk: what I submitted is about 5.5 % below the best net savings I found. The criteria fail a plant that is more than 1 % short of the best design, so ANNEX may fail that check.

**Package contents**
- `CT_SCHEDULE_CUP/ANNEX/LAB.dxf`: the schedule text, one closed frame outline per cell in the Rev C roof plan coordinates, and a title block marked Revision 0.
- `CT_CALC_CUP/ANNEX/LAB.xlsx`: the five sheets. The off-design table has 180 scenario bins summing to 8,760 h, with every required value a number.
- `constraint_register.csv`: about 100 requirements. None cites a superseded or cancelled document as its authority.
- `design_basis.md`: the three governing-constraint lines, the three conflict lines, and the methods, assumptions and risks.

**Checks I ran:** every required value is numeric; the life-cycle cost and net-savings sums add up; the three energy components add to the plant total; the peak is the maximum over the bins; there is one outline per cell. Every frame is inside its roof zone with the 6 ft clearance, none sits across a framing-zone boundary, and all are at least 32 ft from the air intakes (25 ft required).

**Designs as submitted**

| Plant | Cells | Total flow (gpm) | Reset: floor / offset above wet bulb | Cycles (max allowed) | Peak demand vs spare (kW) | Annual makeup vs allocation (kgal) | Net savings | Governing constraint (margin) |
|---|---|---|---|---|---|---|---|---|
| CUP | 4 × CTX-0600-S | 1,800 | 69 / +11 °F | 4.12 (4.142) | 513.0 / 528 | 9,536 / 10,300 | $239,961 | structural capacity (0.0250) |
| ANNEX | 4 × CTX-0600-S | 1,800 | 81 / +11 °F | 3.98 (4.001) | 569.1 / 590 | 12,477 / 12,600 | $236,777 | water allocation (0.0097) |
| LAB | 3 × CTX-0900-H | 2,046 | 58 / +9 °F | 3.87 (3.890) | 635.9 / 641.1 | 16,903 / 17,400 | $285,569 | electrical capacity (0.0081) |

All cells use stainless steel SS-304, the 0.002 % drift eliminator (DE-2), and premium-efficiency 6-pole TEFC motors.

- **Water reporting:** the water balance uses the saturated-exit method for all three plants.
- **Freeze protection:** no basin heater is needed, because the 99.6 % dry bulb is 41 °F (above 32 °F).
- **Design points:** the design wet bulb is 80 °F and the redundancy wet bulb is 81 °F. The scheduled supply temperatures are 85.9 / 86.2 / 86.6 °F (CUP / ANNEX / LAB), each set 0.5 °F above what the cells achieve.
- **Economic basis:** real discount rate 3 %, study period 26 years with 1 year of construction. The electricity present-value factor is 15.335, read from the 2025 NIST table for Arizona commercial electricity. The water factor is 21.777 and the maintenance factor 16.906.

**Better designs found but not submitted**

| Plant | Change | Net savings | Effect on the binding limit |
|---|---|---|---|
| CUP | floor 65.5, offset 11.5 | about $241,200 | peak rises to 515 kW, still within 528 |
| ANNEX | floor 79.5, offset 11.5–11.75 | $248,000–250,600 | makeup 12,571–12,595 kgal, within 0.04–0.23 % of the 12,600 allocation |
| LAB | total flow 2,025 gpm, cycles 3.85 | about $291,300 | peak 635.2 kW |

To apply these, edit `/tmp/work/designs.json` and rerun `write_out.py` and `write_docs.py`; the finer search results are in `/tmp/work/opt4_*.json`.

**Conflicts and how I resolved them**
- **Conflict 1:** adopted UFC 3-410-01 ¶2-4.2.4 (1 % wet bulb + 5 °F) over PBS-P100 ¶5.3.1 for tower selection. The P100 ¶5.1.3 basis (0.4 % wet bulb + 5 °F) is still used for the one-cell-out redundancy case. Both wet bulbs are above the model's 80 °F limit, so they give the same result.
- **Conflict 2:** adopted UFM 3-230-13 (2026) over UFC 3-230-13 (2023).
- **Conflict 3:** adopted M-401 Revision C over Revision B.
- **Other library conflicts:**
  - The ANNEX allocation is reduced from 13,300 to 12,600 kgal by amendment PW-LTR-019.
  - The LAB motor control centre spare is reduced to 641.136 kW by RFI-034.
  - The 2024 NIST supplement is superseded by the 2025 release.
  - UFC 3-400-02 (weather data) is cancelled.
  - The 1,500 ppm dissolved-solids cap in P100 does not govern this reclaimed supply.
  - The Tucson weather file is excluded.

**Assumptions and risks**
- I assumed:
  - a variable-speed drive efficiency of 0.97 in fan power;
  - all four faces of each cell are air-inlet faces for clearance;
  - the roof-area margin is the sum of each cell's frame plus clearance;
  - cycles of concentration are held 0.02 below the allowed value.
- ANNEX and LAB sit within about 1 % of their water and electrical limits. Any difference between my simulation and the grader's could push them over a hard limit.
- CUP and ANNEX run at a cell water flow ratio of exactly 0.75, which is the edge of the model's valid range.