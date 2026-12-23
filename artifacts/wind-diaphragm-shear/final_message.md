## Delivered

`/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`

The archive contains exactly these five files at its root:

- `lateral_schedule.xlsx` — nine required worksheets, with 12 deck zones, 12 chord/collector lines, 73 piers, 72 wall-load/reaction rows, 216 station-shear rows, 144 chord-force rows, 24 drift rows, three convergence rows and seven cost items.
- `diaphragm_plan.dxf` — building-grid plan in feet, with the required layers, deck zones, chords and collectors, and transverse/longitudinal shear and wall-load annotations.
- `constraint_register.xlsx` — `Register` sheet with the required columns and 87 rows.
- `calculations.pdf` — seven portrait Letter pages.
- `design_basis.md` — conclusion first, with both required tables and the resolved source conflicts.

## Key results

The design uses the required semi-rigid DIAPH-MT analysis, reported on an ASD 0.6W basis. Wind inputs include Risk Category III, V = 115 mph, Exposure C, Kd = 0.85, Kzt = 1.19 and Ke = 0.86704455. Computed reference pressures are q at 28 ft = **28.7447 psf**, at 31 ft = **29.3673 psf**, and at 36 ft = **30.3065 psf**.

The modeled as-built roof has **39,600 sf** of diaphragm area. The L1/L2/L3 meshes contain 396/1,584/6,336 elements. For W01 reaction at wall line W, L2/L3 are **53.415/53.480 kip**, a **0.121%** change against the 5% limit. The submitted design quantities use L2.

The selected deck arrangement uses four deck types. Maximum L2 zone demand is **592.92 plf**; maximum L2 utilization is **64.05%**. The L3 envelope also passes, with maximum utilization **87.81%**. All 12 chord/collector lines use PL3x3/8; maximum tension and compression demands are **9.408 kip** and **9.533 kip**, versus ASD allowables of 33.8 kip and 20.3 kip.

Connection checks pass for all 63 panels and 73 qualifying pier legs. The governing B1 demand is **13.384 kip / 14.000 kip** allowable at E201 (95.6% utilization; **0.616 kip** reserve). There are **137 E1 embeds**; maximum E1 utilization is **84.9%**. **18 T1 pairs** are provided where required; the minimum untied stability reserve is **+2.022 kip-ft**. Maximum diaphragm movement is **0.4004 in** against 0.55 in, and maximum pier drift is **0.03994 in** against 0.84 in.

Installed package cost is **$256,339.15**, **$53,660.85** below the $310,000 cap. A lower-cost passing candidate was considered, but its governing B1 reserve was only 0.094 kip; the submitted design retains a larger reserve.

The ZIP integrity, exact member list, workbook schemas and row counts, DXF layers/units/annotations, and PDF format/content were checked. Independent checks reproduced the wind-pressure inputs, wall-line transfers, pier spring stiffnesses and all reported analysis quantities. The IFC take-off was also checked against all 63 panels and 73 legs.

## Conflicts, assumptions and open risks

Current Criteria Rev2, the AHJ letter, A2-specific wind studies, 2026 IFC and roof scan govern; Criteria Rev0, A-101 RevA and the Hall B study were not used. The as-built notch and mechanical well replace the 2024 rectangular roof. The S14 opening and +36 ft tops at N108–N111 follow the IFC/scan rather than conflicting 2024 information.

Other resolved conflicts and assumptions are documented in the design basis: ALTA BM-2 governs Ke; scan-control results resolve the mean/RMS residual labeling discrepancy; and, pending field confirmation, the analysis uses the scheduled 5-ft spacing for standard-zone framing stiffness but the stated 6-ft span for standard-zone deck stiffness, with 4 ft at Z22. Mean WT coefficients were used pending direction on the reported ±0.03 Cp repeatability.

Open items before approval include confirming primer inclusion in the deck rate, actual joist spacing and supplier stiffness, final E1 locations and clearances, weld/inspection and screen-wall connection details, and the applicability/category and movement length for UFC Table 2-1. Maintain temporary precast support until permanent connections are complete; do not modify joists in a way that affects strength without EOR approval. The package requires EOR review and is not construction authorization.