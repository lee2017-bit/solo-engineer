## Delivered

- `output/solution.py` — self-contained, deterministic IFC4 builder. It reads no drawings or network data and writes to `sys.argv[1]`, defaulting to `output/model.ifc`.
- `output/model.ifc` — coordinated hall model.
- `output/reconciliation.json` — drawing-note reconciliation, measured route diagnostics, conflicts and assumptions.

## Verification and route results

The IFC is IFC4 with millimetre project units. It contains **1,938 physical shapes** and passes `express_rules=True` with **0 issues**. An independent world-coordinate AABB audit found **0 pairs overlapping by more than 2 mm**.

Each route is connected to its marked entry: telecom, power, CHW supply and CHW return each audit as one connected component. The two CHW circuits remain physically separate, as appropriate for supply and return. Minimum row coverage is **98.0597%** for telecom, **99.6322%** for power and **99.5164%** for each CHW circuit; all exceed 80%. All 22 CRAHs are within **1,253.22 mm** of CHW, against the 2,500 mm limit.

- Route lengths, including fitting allowances: telecom **131.1 m overhead**; power **146.1 m underfloor**; CHW supply and return **159.0 m each underfloor**.
- Lowest overhead route surface: **+2,740 mm**, 140 mm above the 2,600 mm minimum.
- Minimum measured service-to-sprinkler deflector gap: **708 mm**; no 460 mm clearance or 450 mm obstruction-zone violations.
- Tray-to-busway surface separation: **3,426.5 mm**.
- PDU-top to nearest CHW-pipe-top vertical clearance: **2,124.85 mm** at all six PDUs. Nearest-route plan centreline distance: **1,196.75–1,791.48 mm**.
- Minimum underfloor clearance to the access-panel underside: **130.85 mm**.

A rebuild was byte-identical; the IFC SHA-256 is `183c567a379e72a538679498d75a5ccca4c5b8af9d8ecab780cdeb00f9c0abce`. Build time was approximately **12 seconds**.

## Conflicts and open items

- **PDU-01 location:** A-601 lists tile `A05`, while A-101 places the unit at the east-side location consistent with local `AJ05`. The model follows the plan and preserves the schedule literal in its properties; architect confirmation is still needed.
- **Tile labels:** The plan’s `AA..BT` labels differ from the local `A..` schedule convention. The model treats the plan labels as offset/global gridline references and uses the local schedule grid.
- **Headroom interpretation:** A-602 schedules the containment-roof underside at **+2,000 mm**, below a literal 2,600 mm requirement if applied to all fixed fit-out. The model retains the roof and applies the 2,600 mm minimum to overhead MEP routes; design-authority confirmation is needed.
- CHW supply and return are separate connected circuits in one logical IFC system. A checker that requires the combined pair to be a single geometric component would interpret connectivity differently.
- Entry elevations are not shown; slab thicknesses are placeholders; column sections and containment extents are inferred; and the “No slab this area” note has no dimensioned in-room boundary. These assumptions are recorded in the reconciliation log.
- Optional supports and service drops are omitted. Confirm support layout against the noted **1,500 mm maximum busway spacing** and complete equipment branches, taps and terminations during shop coordination.