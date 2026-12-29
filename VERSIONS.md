# How the receiving recommendation changed

The [first case](https://github.com/Gunavardhan0909/supplier-quality-process-improvement/tree/83ee6c7) flagged 17 additional lots in the simulated register. [Review events](https://github.com/Gunavardhan0909/supplier-quality-process-improvement/tree/76a0315) kept failed checks visible. [A separate semiconductor study](https://github.com/Gunavardhan0909/supplier-quality-process-improvement/tree/9204d0e/manufacturing) tested the strength of evidence before changing inspection rules. The [new molding project](molding/README.md) has its own development history and source.

## v2.0 · How reliable is 110 minutes?

The Excel fixture has exactly ten lots a week. The six weekly counts of newly held files were 2, 3, 2, 4, 3 and 3. At three minutes per file plus twenty per new hold, **110 minutes covers this exact sequence**. The supplier data and timings are simulated.

What if the same files arrive in a different order? Randomly permuting all 60 files makes each placement of the 17 new holds equally likely. Keep six groups of ten, let unfinished work carry forward and discard unused time. The [Python calculation](Database/arrival_risk.py) counts combinations without listing every ordering. For each possible weekly count h it multiplies the previous state's weight by the number of ways to choose h of that week's ten slots. States keep holds allocated, outstanding minutes and peak outstanding minutes. The final count must equal 60 choose 17. A small case is independently checked by full enumeration.

| Weekly minutes | No work rolls over in any week | All work cleared by week six | 95th percentile of peak backlog |
|---|---:|---:|---:|
| 110 | 44.76% | 87.41% | 40 min |
| 130 | 85.88% | 97.53% | 20 min |
| 150 | 97.91% | 99.65% | 0 min |

**Decision.** Protect 110 minutes as a base and test access to up to 40 additional minutes during a busy week. Under a proposed 95% no-rollover criterion, 150 is the first qualifying budget in the [tested grid](Data/ArrivalRisk.csv). That probability assumes the full amount is available whenever needed. Supplier clustering, changing volume or slower reviews could make the assumption optimistic. Time actual checks before budgeting or promising service. The original Excel and PDF preserve the earlier decision.

~~~sh
python Database/arrival_risk.py
python Database/test_arrival_risk.py
~~~
