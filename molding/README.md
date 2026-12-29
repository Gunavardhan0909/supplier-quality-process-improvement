# Manufacturing quality analytics and continuous improvement

**When should an injection molding team investigate a missing weight?** The process engineer needs a reliable weight trend. The quality lead needs a manageable list of traceable exceptions. Treating zeros as measured weights can make a recording gap look like a change in the parts.

## v0.2 · Would one case per uninterrupted run work?

**Pilot the grouped queue alongside the existing review.** Open at the first zero. Link consecutive zeros only when the date, condition and lower workpiece sequence agree. Escalate on the third. A positive weight ends a run, but only a reviewer can close a case.

| Historical period | Cycles | One case per zero | Grouped cases | Runs reaching three |
|---|---:|---:|---:|---:|
| June 5–11 | 3,101 | 64 | 58 | 0 |
| June 12–14 | 4,760 | 2,789 | 18 | 4 |
| Total | 7,861 | 2,853 | 76 | 4 |

[Open the case log](results/cases.csv) · [Compare conditions](results/conditions.csv) · [Inspect the SQL](monitor.sql)

The apparent reduction is concentrated in two unusual conditions. Removing just those conditions leaves 92 flagged cycles in 74 cases. Waiting for three consecutive zeros before opening a case would leave 78 flagged cycles without a case. Retain the first-cycle trigger. This retrospective exercise counts hypothetical openings. It cannot measure time saved, product quality or the number of distinct physical causes.

### Is the measured process stable enough to set limits?

![Weight readings on reference 03 against provisional control limits](results/weight.png)

Use only reference 03 to avoid combining intentionally different conditions. The first 250 cycle IDs give 243 positive measurements and seven unknowns. Estimate sigma from the mean absolute difference of consecutive positive weights divided by 1.128. Never span a missing reading. Freeze the early mean (84.5523) and three-sigma limits (84.4877 to 84.6169). See the [NIST individuals chart method](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc322.htm).

Thirteen readings in the fitting period cross the limits. Of 512 positive readings in the later period, cycles 5295, 5296, 5442 and 5698 cross them. One later reading is unknown. Serial dependence and early drift can distort these limits. The baseline warrants investigation. Keep the limits provisional. The experiment supplies no approved tolerance or stable baseline for a capability claim.

Run **python monitor.py** then **python test_monitor.py** in this directory. [Every point](results/reference_chart.csv) can be checked against the source. To redraw the optional chart install Matplotlib and run **python figure.py**.

## v0.1 · Collect, reconcile and load

The experiment covers 7,861 lower workpieces under 47 labeled conditions across eight dates. There are 5,008 positive weights and 2,853 zeros. The raw mean is 53.341 in the source units. The positive-only mean is 83.729. Neither pooled mean is a target because the experiment deliberately varied process conditions.

**Decision.** Retain the raw value and keep zeros visible in the exception count. Exclude them from weight averages pending investigation. A condition with no positive readings gets a blank mean. Two entire reference conditions, 02 and 04, account for 2,761 zeros. A missing file reference accompanies 2,781 zero records. Some positive readings also lack a file reference. The data do not establish why.

### Run locally

From this directory in Python 3.12, run the following commands. No third-party packages or network access are required for the bundled sample.

~~~sh
python load.py
python test_load.py
~~~

The [SQL schema](schema.sql) retains the source digest and each original cycle key. [The importer](load.py) checks the input, parses European dates and loads condition names and cycles in one transaction. Running it twice leaves the count unchanged. Duplicate or skipped cycle IDs and invalid measurements fail the import. The local database stays out of Git.

### Provenance

Nikolai West and Marco Klute (2025), [Cross-process-chain dataset archive, version 1.1](https://doi.org/10.5281/zenodo.17240390). [Zenodo record](https://zenodo.org/records/17240390) · [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).

The [compact extract](data/cycles.csv.gz) contains all rows from injection_molding/lower_workpiece/static_data.csv. [Collection code](collect.py) retains lower workpiece ID, condition, date, weight and Q304, converts decimal commas and derives a flag for the literal Missing in the file name field. Q304 is retained under its source code. Do not infer engineering units or a failure from that field. Clock times are omitted because many source rows have 00:00:00. Sequence follows lower workpiece IDs.

To verify against the publication, download class_values.zip from Zenodo and run **python collect.py /path/to/class_values.zip**. It verifies the selected CSV member by SHA-256 and compares the uncompressed extract with the bundled release. Only that member is required. No screw-driving records, supplier lots or recall notices are joined. Experimental conditions and logging gaps are distinct from production rejects.

Independent student analysis by Gunavardhan Reddy Aleti. No plant deployment or financial savings are claimed.
