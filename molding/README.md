# Manufacturing quality analytics and continuous improvement

**When should an injection molding team investigate a missing weight?** The process engineer needs a reliable weight trend. The quality lead needs a manageable list of traceable exceptions. Treating zeros as measured weights can make a recording gap look like a change in the parts.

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
