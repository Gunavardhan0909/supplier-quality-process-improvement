# Supplier quality and corrective action study

Gunavardhan Reddy Aleti · Independent student project · December 2026

What evidence should a receiving team check before forwarding a supplier lot for disposition? This project compares two, four and five controls, estimates the work they create, and provides an audit and corrective action register.

[Case study overview](README.md) · [Reproduce the analysis](docs/Methods.md)

## Start with Excel on Mac or Windows

Extract the folder. Open [Supplier_Quality.xlsx](Supplier_Quality.xlsx) in Excel. The first tab shows the initial workload and oldest overdue items. START.HERE gives the sequence for updating the 16 sheets. Amber cells are editable. Keep an unchanged master and save a new working copy. The workbook contains no macros.

Read the [case study](Supplier_Quality_Case_Study.pdf) for the six-page analysis, source investigation, method, workload, audit workpaper and proposed pilot. The 12 CPSC notices and three manufacturer disclosures from Japan are public. All internal activity, lots, unit volumes, people, responsibility assignments and labor times are constructed for training. Pilot is empty. No impact on production, customer outcomes, savings or actual defect rates has been measured.

### Five-minute demonstration

1. In Screening, select US, A1647 and Anker. Two notices match. Switch the model to A1652, then switch the market to JP. The JP search returns one notice. Keep each jurisdiction separate. Follow the official links in Notices to review actual scope.
2. In Lots, compare L003, L008 and L017. Filter New hold to 1. The 17 newly flagged lots include 3,325 units. L008 has two gaps but adds only one hold. L017 was already held at the basic check. Return the filter to all values.
3. In Capacity, compare the designs at rows 47–49. The four-check rule misses four files with only debris evidence missing. The proposed rule requires all five checks. ControlTests replays the 32 binary combinations against fixed expected decisions.
4. Change Settings C13 from 80 to 100. Final backlog falls to zero, but week four still has 10 minutes outstanding. At 110 there is no weekly rollover. Restore 80. Time a real process before estimating permanent staffing.
5. Trace AU06 to NC09, RC09 and CA13. Inspect the source records by ID. Ask what would prove a supplier omission versus an import mismatch. Keep the cause at Hypothesis until the evidence is sufficient.
6. In a disposable copy, make CA05's reviewer the same person as its owner and set the status to Verified. Effective state should flag the row even if dates and proof are supplied. Choose an independent reviewer, add a valid verification date and passing proof. The action leaves the queue. NC04 stays open while CA12 remains unverified.

## Work instruction SQ-06 for the pilot

**Scope.** Use only for a defined process where all five records are applicable. The buyer and engineering lead must confirm the applicable specification, effective dates and acceptance criteria. This exercise cannot authorize release of any product.

**Receiving.** Record a unique lot key, week, supplier and positive whole unit count. Enter OK when the record was found, matched and reviewed. Enter Gap if absent, late, conflicting or otherwise insufficient. Missing or duplicate keys need correction. Keep all source evidence under the pack reference in Lots column R. The supplied DEMO references describe constructed test cases only.

| Check | What to match | Who resolves a discrepancy |
|---|---|---|
| Certificate | Correct supplier, part, revision, lot, quantity and required approval | Receiving |
| Trace | Physical receipt key to build batch and supplier genealogy | Receiving and supplier quality |
| Weld | Tool ID and inspection or replacement history applicable at build time | Engineering |
| Material | Actual material and revision to approved specifications and change records | Supplier quality |
| Debris | Dated process check and exception disposition linked to the relevant lot or shift | Operations |

**Disposition.** Hold means route to the designated quality procedure. Review means documentation is ready for a separate quality decision. Record the assignee and follow-up date in S:T. Use U:W for a different reviewer, the actual date and a reference to the controlled decision. Logged confirms the reference is present. It does not define a release decision. Retain the original evidence in the controlled system.

**Corrective action.** Enter the requirement, observed evidence, gap and containment. Test the five whys against alternatives. Document how a proposed cause could be disproved. Establish the implementation date, evidence and independent verifier. Mark Verified only after a passing test. A failed check requires reopening, retaining the failed test evidence and scheduling new work. A finding closes only with a confirmed cause, at least one corrective action and all related actions verified. The fieldwork status is independent.

**Pilot.** Select cases independently of what the proposed rule flags. Include both held and advanced files. Record Hold or Review in Pilot E before unblinding the manual result in D. A confirmed gap advanced to Review is a miss. A complete file put on Hold is an unnecessary hold. Compare the latter with the complete-file denominator at row 117. A separate operator and reviewer, evidence reference and unique case ID are required.

The default goal is a one-sided 95% upper bound of 5% on misses among confirmed exceptions. With zero misses this requires 59 independent confirmed exceptions. Complete files do not count toward 59. Stop on a miss, investigate, revise the process and start a new version. Do not count seeded logic tests as field observations. Agree on a tolerance for unnecessary holds before the trial. The 100-row pilot is a starter log. If more cases are needed, retain the complete sampling frame and extend the design before drawing conclusions.

**Weekly review.** Inspect Checks, then all records with Check data, Check record or overdue status. A coordinator collects the requirements, masked sample, findings, evidence references and open actions. Keep date-stamped snapshots. The workbook is a prototype and does not include authenticated sign-off, document version control or a tamper-resistant audit history.

## Power BI Desktop project on Windows

1. Keep the entire PowerBI folder together. Use a current version of Power BI Desktop supporting PBIP projects and the enhanced PBIR report format. Enable those options in Desktop if your build requires it. Open **PowerBI/Quality.pbip** and select Refresh. A blank DataPath loads the embedded eight-table demonstration. There is no saved model cache.
2. To use Excel, resolve any exceptions on Checks, recalculate and save the workbook. In Power Query, open Manage Parameters, select DataPath and enter a full local Windows path such as C:\Quality\Supplier_Quality.xlsx. Apply changes and refresh. Keep table names and headers unchanged. Eight tables named qdSettings, qdPeople, qdNotices, qdAudits, qdFindings, qdInvestigations, qdActions and qdLots supply the model. The query checks the saved validation columns. Blank reserved rows are ignored.
3. To use Access, set DataPath to the closed .accdb file. A compatible Access database engine is required. The original JSON register is also supported. Use one source per refresh. The files do not synchronize or write back to each other.
4. Confirm the measures below after refresh and save a .pbix from Desktop if needed. Keep private paths, operational evidence and cached data out of any public repository.

| Report page | Expected demonstration results |
|---|---|
| Supplier lot study | 60 lots, 6 basic holds, 23 full holds and 3,325 units in additional holds. Confirm 17 distinct rows with new holds. |
| Action review | 15 open, 4 overdue, 2 awaiting review, oldest 18 days on December 19, 2026. |
| Internal audits | 6 audits, 11 findings, 9 open and 5 without a confirmed cause. |
| Public evidence | 12 US notices, 3 JP disclosures, 4 recurring market-brand-model combinations and 2 linked expansions. |

The Power BI report handles the lot, action, audit and source views. Staffing assumptions, validation trials, receipt sample and lot decision log remain Excel workpapers. The model index groups by market, uppercase brand and trimmed model code, with suffixes retained. It is a full-source comparison and is separate from the notice table filter context.

## Access database builder on Windows

Full desktop Microsoft Access and Windows PowerShell are required. Extract locally and keep the Queries folder with Build-Quality.ps1. Review the script and follow local policy. Open PowerShell in the Access folder and run

~~~powershell
.\Build-Quality.ps1
~~~

The builder creates a new Quality_Desk.accdb from Data/Register.json. It preserves existing files. Set a different -OutputFile for another copy. The build creates eight tables and entry forms, relationships, validation rules, 15 saved queries and four reports. It checks record counts and opens queries before delivering the finished file. A failure message identifies the stage and temporary database.

| Task | Access objects |
|---|---|
| Assign people and set the review date | frmPeople and frmSettings |
| Screen incoming lot files | frmLots, qLotControls, qAdditionalHolds, qSupplierWorkload and rptAdditionalHolds |
| Document an audit and trace its source | frmNotices, frmAudits, frmFindings, qSourceTrace and rptAuditSummary |
| Investigate and verify | frmInvestigations, frmActions, qFindingStatus, qNeedsInvestigation and rptFindings |
| Run a review meeting | qOverdue, rptOverdue, qOpenByOwner and qAwaitingReview |
| Check cross-table chronology | qTimelineExceptions should return no rows before reporting |

Use unique IDs, dates without times and one Main settings row. Complete the controls in the approved source system. This builder creates a separate copy of the eight registers. Excel-only decision notes and pilot records stay in Excel.

## Evidence and validation

The Notices sheet contains direct links. The JP references are English summaries of manufacturer disclosures and local project labels. US initial and expanded scope are linked. Unit counts refer to the stated US scope, with only the new models shown on the ESR expansion. Incident counts can overlap. The screening index is a fixed 33-entry snapshot. Rebuild the index when the source selection changes. Never use it to certify that a product is safe.

Data contains the eight-table register and flat source, control test, lot and receipt records. The 60 simulated lots span six weeks with ten lots per week. The three suppliers are fictional. The file deliberately contains simultaneous gaps to test deduplication. It is unsuitable for estimating population prevalence or ranking actual suppliers.

The Excel workbook was opened in Excel for Mac. Recalculation tests on a reopened copy covered a new lot, revised capacity, missing data, duplicate IDs, separate markets, independent verification, deadline rollover, ranking, pilot misses and unnecessary holds. The 15 saved SQL queries run in SQLite with an equivalent date calculation. The SQLite copy is independent of Excel and Access. See [reproduction steps](docs/Methods.md). The Microsoft project and report definition files passed schema checks. Relationships, field bindings and source tables received separate checks. Native Access creation and Power BI refresh, DAX and rendering still require validation on Windows.

## Further reading

[ISO 9001 Auditing Practices Group guidance](https://www.iso.org/files/live/sites/tc176sc2/files/documents/ISO%209001%20Auditing%20Practices%20Group%20docs/Auditing%20General/APG-DocumentNonconformity2015.pdf) · [NIST exact binomial limits](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm) · [Power BI project format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) · [Excel connector](https://learn.microsoft.com/en-us/powerquery-m/excel-workbook)

## When a corrective action fails a retest

Run these commands from the repository root with Python 3.12. The demonstration reads the published SQLite database into memory. It leaves the original files intact.

~~~sh
python3 Database/build.py
python3 Database/demo_review.py
python3 Database/test_verification.py
~~~

1. Follow action CA01 on finding NC01. The original repeat-code check passed. The [migration file](Data/ReviewOutcomes.csv) explicitly identifies the three historical passes and the builder reconciles their reviewers, dates and evidence with the register.
2. A new challenge file exposes a missed code. A reviewer other than the owner records a failure, the evidence and a follow-up date. The action becomes Reopened, the finding opens and the item appears in qReopened. Use this queue to assign follow-up.
3. After correction, the reviewer adds a passing retest. The action leaves the queue. NC01 closes because all its actions now meet the closure rule. The failed review remains in tblReviewEvents.

The [review rules](Database/verification.sql) reject an owner approving their own action, missing evidence, backdated events and direct edits to completed reviews. Always enable foreign keys on a new SQLite connection. Structured outcomes determine state. A person still has to judge the supporting evidence and authorize the decision.

This extension runs in SQLite. The Excel, Access and Power BI examples still show the original case. They do not synchronize with the event log. Production use would require authenticated reviewer identities, permission controls, change records, backups and an approved procedure.
