# Should a quality engineer add a screening rule?

**Keep the existing test and investigate two signals before changing it.** Of 1,567 semiconductor test records, 104 failed. Two measurements separated passes from failures in July and August. Both effects weakened in September and October, and neither met the statistical threshold for confirmation. Using either measurement to reject production would be premature.

This is an independent study of historical manufacturing data. The [receiving case](../README.md) uses simulated battery lots. There is no shared product, supplier or join key between the studies.

![Monthly failure fractions and the two candidate measurements in the two time periods](outputs/yield.png)

## What changed over time?

| Period in 2008 | Failed / tested | Failure fraction | Use |
|---|---:|---:|---|
| July and August | 65 / 618 | 10.52% | Rank candidates and set a reference |
| September and October | 39 / 949 | 4.11% | Test the candidates on later records |

The lower later fraction could reflect a different production mix, sampling or process change. There are no intervention records to attribute the difference to a specific action.

## From the source to the decision

1. **Preserve row order.** The [loader](yield_review.py) verifies the archive checksum and pairs each row of the 590-column measurement matrix with its pass or fail label before parsing dates. There are 33 repeated timestamps beyond the first occurrence. A timestamp join would risk duplicating tests. Keep all 1,567 records and flag missing readings. The matrix contains 41,951 missing cells.
2. **Track the denominator.** A [SQL window](yield.sql) divides failures by tests across the latest seven active dates, including the current day. This weights busy days correctly. The [monthly table](outputs/monthly.csv) includes 95% Wilson intervals. The [daily screen](outputs/daily.csv) compares later counts with an upper binomial tail at the earlier rate, using 0.05 divided by 46 active dates. No day crossed that threshold. This exploratory screen assumes independent tests and treats an estimated reference as fixed. It cannot establish process stability.
3. **Select on early records only.** Exclude constant signals and require 80% coverage plus ten valid records from each outcome. Use available observations per signal, retaining ties. Of [420 comparisons](outputs/discovery.csv), two passed a two-sided Mann–Whitney test with Benjamini–Hochberg adjustment at 5%. Correlated signals and nonrandom missingness limit interpretation.
4. **Check the five highest-ranked signals on later records.** Require an early adjusted value at or below 0.05, the same effect direction and a later two-sided Bonferroni-adjusted p-value at or below 0.05. [None qualified](outputs/replication.csv). The two leading signals are shown below. The column indices start at zero.

| Column | Early AUC | Early adjusted q | Later AUC | Later adjusted p |
|---|---:|---:|---:|---:|
| 59 | 0.666 | 0.0048 | 0.581 | 0.437 |
| 21 | 0.644 | 0.0350 | 0.592 | 0.255 |

AUC here measures how often a failed unit has a higher reading than a passing unit, with half credit for ties. A value of 0.5 indicates no rank separation. These values do not estimate a failure probability. Only 39 later failures were available, so a weaker signal could have gone undetected.

## What an engineer would need next

Ask for the measurement definitions, units, test sequence, calibration records, product family and equipment or batch IDs. Verify that each signal is available before the final test. Check repeatability and instrument differences. With engineering input, set acceptable missed failures and false holds before collecting a fresh sample across shifts. Log both outcomes while leaving existing inspection in place. Escalate any missed critical failure for review. The anonymized data cannot establish a physical root cause or a specification limit.

## Reproduce with Python 3.12

Run from the repository root in a fresh environment. The final command is optional and needs Matplotlib.

~~~sh
python -m pip install -r manufacturing/requirements.txt
python manufacturing/yield_review.py
python manufacturing/test_yield.py
python -m pip install matplotlib
(cd manufacturing && python chart.py)
~~~

**Source and license.** McCann, M. and Johnston, A. (2008). [SECOM](https://doi.org/10.24432/C54305). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Original dataset page](https://archive.ics.uci.edu/dataset/179/secom). The archive is redistributed unchanged. The time split, derived tables, statistical tests, chart and recommendations are my analysis.
