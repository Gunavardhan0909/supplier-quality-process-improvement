# Open and check the report

On Windows, keep this folder intact. Open **Molding.pbip** in Power BI Desktop and refresh the embedded snapshot. No external account, data path or live factory connection is required. For a fresh local build, run **python monitor.py** and **python report.py** from the molding folder before opening the report. This generator manages the report definitions. Preserve manual edits separately.

| Page | Acceptance check |
|---|---|
| Review workload | 7,861 cycles, 2,853 zeros, 76 cases and four escalations. Filtering Runs to reference_04 should show 1,607 zeros and one case starting at 5805. |
| Provisional control limits | 755 positive weights, eight unknowns, 17 signals and 2.25% signals among positive readings before display rounding. Selecting Replay should give 512 readings, one unknown and four signals. |

Runs has one row per condition. A single-direction relationship filters Alerts, which contains one row per case. Date selections on Alerts do not change the all-run cards. Weights covers reference 03 only and stands alone. These pages answer different questions. Never divide cases by the number of affected rows to infer a defect rate.

Run [Measures.dax](Measures.dax) in query view for the five headline values. [Python validation](../test_report.py) checks extracted model data, keys, visual references and bounds. Native display, DAX evaluation and refresh on Windows are pending. A stable process and valid specifications would be needed before discussing capability.
