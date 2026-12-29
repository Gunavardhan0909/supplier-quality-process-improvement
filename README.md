# Supplier quality at receiving

**Which records should a buyer check before a battery lot moves to quality review?**

A certificate and a matching lot number can both be present while the supplier’s process records are incomplete. In a simulation of **60 incoming lots**, the two existing checks held six files. Three more checks flagged **17 additional files covering 3,325 units**.

**Recommendation** — Pilot all five checks alongside the existing process. The workbook’s 110 minutes clears the example sequence. [Reordering those same files](VERSIONS.md) shows that only 44.76% of random placements avoid weekly spillover at that budget. Test access to 40 additional minutes, then replace the assumptions with observed timing. A hold means someone needs to investigate a document gap. It says nothing conclusive about the physical condition of a unit.

[Read the six-page case study](Supplier_Quality_Case_Study.pdf) · [Download Excel](Supplier_Quality.xlsx?raw=true) · [Follow a worked example](GUIDE.md) · [Reproduce the numbers](docs/Methods.md)

[Follow the versions and check a pilot](VERSIONS.md) · [Download the blank pilot sheet](Data/PilotTemplate.csv)

## Related manufacturing project

[Injection molding quality and continuous improvement](molding/README.md) uses a separate experiment with 7,861 workpieces. It includes an 8D investigation, an independent replay and a two-page Power BI project. No receiving lot is linked to a molded part.

## How do we know a correction worked?

A failed retest reopens the finding and puts the action in a follow-up queue. A later pass can close the finding while preserving the failed check. [Run the SQLite example](GUIDE.md#when-a-corrective-action-fails-a-retest) or [inspect the review rules](Database/verification.sql). The Office examples retain the original snapshot.

**Separate manufacturing study** · [Would two signals justify screening semiconductor parts?](manufacturing/README.md) I tested 420 measurements against actual pass/fail results from 1,567 UCI SECOM records. Neither leading signal held up on later records. The study explains why I would keep the existing test and request measurement definitions before changing inspection.

## What changed the decision

The three options use the same 60 simulated files. Every row represents one lot, regardless of its size or number of missing records.

| Required records | Files held | Incomplete files that advance | Units in newly held lots vs. baseline |
|---|---:|---:|---:|
| Certificate and lot identity | 6 | 17 | 0 |
| Add tool history and material approval | 19 | 4 | 2,575 |
| Also require a debris-control record | 23 | 0 | 3,325 |

Four files covering 750 units lacked only the debris record. Dropping either of the other two process checks would miss five files. That makes a five-check pilot worth testing. The five fields also define completeness, so zero misses here confirms the rule works as written. Its real-world performance remains unknown.

![Excel dashboard with the simulated six-week workload, gaps by type, overdue actions and unstarted pilot](docs/Excel-Dashboard.png)

## Follow one lot

**L003** represents 300 units with a certificate and matching identity. The welding-tool history is missing. The proposed rule sends the file to quality for review.

A missing attachment could mean the supplier never submitted the log. It could also mean the receiving system dropped the link. The [audit workpaper](Supplier_Quality_Case_Study.pdf#page=5) follows finding **NC09** through investigation **RC09** and action **CA13**. Compare the purchase requirement, original submission and imported record before deciding which process to change.

## What is real and what is simulated

- **Public evidence.** I reviewed [12 US Consumer Product Safety Commission recalls and three Anker Japan disclosures](Data/Source_Register.csv). The US notices support model screening. The Japanese investigations informed the three proposed controls. A shared model number cannot establish a shared supplier lot or cause.
- **Constructed exercise.** The 60 lots, 30 receipt examples, supplier names, employees, internal audits, actions and timing assumptions are simulated. The review date is fixed at December 19, 2026 to make the example reproducible.
- **Proposed field test.** Have an independent reviewer assess both held and advanced files. Stop on a missed exception. With zero misses in 59 independent confirmed exceptions, the one-sided 95% upper limit falls below 5%. Track unnecessary holds among complete files separately. The field pilot has not been run.

## Explore the project

| If you want to… | Start here |
|---|---|
| Review the recommendation and pilot design | [Six-page PDF](Supplier_Quality_Case_Study.pdf) |
| Try the checks and change weekly capacity | [Excel workbook](Supplier_Quality.xlsx?raw=true) and [walkthrough](GUIDE.md) |
| Inspect the underlying data on Mac or Windows | [SQLite database](Database/Supplier_Quality.sqlite?raw=true), [build and test script](Database/build.py) and [sensitivity queries](Database/sensitivity.sql) |
| Review the audit and corrective action workflow | [Work instruction SQ-06](GUIDE.md#work-instruction-sq-06-for-the-pilot) and [register](Data/Register.json) |
| Explore the four report pages on Windows | [Power BI project](PowerBI) with embedded sample records |
| Create the forms, reports and queries on Windows | [Access builder](Access) and [setup instructions](GUIDE.md#access-database-builder-on-windows) |

Download the complete repository using **Code → Download ZIP** and extract it before opening the Windows projects. The Excel workbook and SQLite analysis work independently. Power BI report definitions and field bindings passed structural checks. The Access queries were tested in SQLite. Native Access creation and Power BI refresh and rendering still need a Windows test.

**Gunavardhan Reddy Aleti** · Independent student project · December 2026
