# How to reproduce the supplier quality study

[Overview](../README.md) · [Operator guide](../GUIDE.md) · [Case study](../Supplier_Quality_Case_Study.pdf)

## 1. Reconcile the records

The [source register](../Data/Source_Register.csv) is a purposive sample of charging-product notices published between November 2023 and December 2025. It supports an investigation of recurring identifiers and changes in scope. There is no sampling frame for estimating industry incidence or comparing brand safety. Each row links to its original publication. JP keys are local shorthand for the manufacturer’s Japanese disclosures.

Use the announcement date for time analysis. For example, US notice 25-011 was issued in October 2024. Keep identifiers as text. Split lists of models on commas, trim whitespace, uppercase for comparison and preserve punctuation and suffixes. Count each code once per notice. This yields 33 notice–model pairs and four repeated market–brand–model combinations. US models A1647 and A1652 recur. In Japan, A1647 and A1642 recur.

The ESR expansion adds 2G505. The original 2G505B is distinct. The expansion row carries the incremental US units and newly added model only. Incident counts can overlap across notices. A blank US count for a Japanese source means unavailable or inapplicable. Never impute a zero or sum all reports into a failure rate.

## 2. Understand the database

[Register.json](../Data/Register.json) holds 127 source rows across eight tables. The SQLite builder converts empty strings to nulls, checks ISO dates, preserves IDs as text, loads the parent and child tables and adds a separate model lookup. The source CSV and lot CSV must agree with the JSON register.

| Table | Rows | Key and meaning |
|---|---:|---|
| tblSettings | 1 | SettingID fixes the review date for the snapshot |
| tblPeople | 6 | PersonID identifies a fictional owner, reviewer or analyst |
| tblNotices | 15 | RecallID links each publication to its source and any prior scope |
| tblAudits | 6 | AuditID identifies a practice audit and its criteria |
| tblFindings | 11 | FindingID connects an audit, a reference notice and an owner |
| tblInvestigations | 10 | InvestigationID links a cause assessment to one finding |
| tblActions | 18 | ActionID identifies a task, due date, owner, evidence and review |
| tblLots | 60 | LotID identifies a simulated file with five evidence fields |
| tblNoticeModels | 33 | Derived composite key of RecallID and ModelCode |

Findings can have multiple actions. Count findings before joining to action detail or use distinct finding keys. Lots are a separate exercise. No join connects a simulated receipt to a real recalled unit. The [30 receipt examples](../Data/Receipt_Fixtures.csv) and [32 test combinations](../Data/Control_Tests.csv) are separate workpapers.

## 3. Run the checks

From the extracted repository root, use Python 3.9 or later with SQLite 3.32 or later. The script uses only the standard library. The first command runs in memory. The second saves a new database if the target is unused.

~~~sh
python3 Database/build.py
python3 Database/build.py --save review-copy.db
~~~

The script checks source counts, data types, foreign keys, record chronology, action deadlines, reviewer independence and the 32 possible input combinations. It also reads the workbook’s saved results and compares the Power BI sample with the source. These checks do not run DAX or launch Access.

The included SQLite database has the same 15 saved queries as Access plus three [analytical views](../Database/analysis.sql). The builder translates Access day differences to SQLite calendar-day subtraction. All data copies are independent. After changing the demonstration, keep a separate version and revisit the expected results before interpreting any failed test.

On a Mac, open Terminal in the extracted folder. To inspect the existing database directly, run the following commands.

~~~sh
sqlite3 -readonly -header -column Database/Supplier_Quality.sqlite "SELECT * FROM qRuleComparison;"
sqlite3 -readonly -header -column Database/Supplier_Quality.sqlite "SELECT * FROM qAdditionalHolds ORDER BY WeekNo, LotID;"
sqlite3 -readonly -header -column Database/Supplier_Quality.sqlite "SELECT ActionID, FindingID, DaysLate FROM qOverdue;"
sqlite3 -readonly -header -column Database/Supplier_Quality.sqlite < Database/sensitivity.sql
~~~

## 4. Challenge the proposed control

The 60 constructed files contain 30 gaps across 23 lots. L008 lacks tool and material evidence. It counts once. L017 already failed intake. Its other gaps add no new hold. The base rule advances 17 of the 23 incomplete files. That fraction describes the test set only.

Keep both intake checks and remove one process check at a time. A lot is missed only when the omitted requirement is its sole gap.

| Omitted record | Lot IDs that would advance | Units in those lots |
|---|---|---:|
| Tool history | L003, L022, L033, L044, L051 | 1,200 |
| Material approval | L011, L032, L037, L043, L056 | 850 |
| Debris control | L013, L023, L036, L057 | 750 |

For a process where all three documents are applicable, every four-check option misses at least four examples. No severity score or financial value is assigned to a missing record.

## 5. Test the staffing decision

The starting assumption adds three minutes per incoming file and twenty minutes per newly held lot. Existing holds are already part of baseline work. Total added effort is 60 × 3 + 17 × 20 = 520 minutes. Carry unfinished minutes forward and discard unused capacity.

| Minutes per file | Minutes per follow-up | Six-week demand | Peak week | Queue after week six at 110 minutes/week |
|---:|---:|---:|---:|---:|
| 3 | 10 | 350 | 70 | 0 |
| 3 | 20 | 520 | 110 | 0 |
| 3 | 30 | 690 | 150 | 60 |

At the base timing, a flat 100 minutes clears the final queue but leaves 10 minutes after week four. A 110-minute allowance meets the same-week goal in all six weeks. If follow-ups instead take 30 minutes, the peak requires 150 minutes. Time both tasks separately during the pilot and keep supplier response delays out of hands-on labor.

## 6. Decide whether to expand

Record the initial route before the second reviewer sees the case. Compare that route with the independent assessment, including files that advanced. A missed exception is a confirmed incomplete file that advanced. An unnecessary hold is a confirmed complete file that was held. Report both denominators. Agree on the acceptable false-hold rate and labor budget before testing.

With zero misses, the one-sided 95% upper bound is 1 − 0.05^(1/n), where n counts independent confirmed exceptions. At 58 the bound exceeds 5%. At 59 it is about 4.95%. Keep the rule version stable. If cases cluster by supplier incident, reconsider the sampling design. Stop on a miss, investigate and retest a revised version with fresh evidence.

The [pilot log](../Supplier_Quality.xlsx) is intentionally empty. Real evidence, independent sign-off and measured capacity would be required before expansion. No defect reduction, cost savings, certification or external audit is claimed.
