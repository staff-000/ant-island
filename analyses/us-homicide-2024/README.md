# U.S. homicide by offender and victim race, 2024

> **Provisional-data notice:** The detailed race matrix is provisional; **541 cases remain unreconciled**. Use the published FBI Table 6 as the primary benchmark. The separate Asian/Native/Pacific Islander reconstruction is provided for audit and must not be presented as a verified reproduction.

Start with [the readable tables and percentages](processed/tables.md). Machine-readable results are in [results.json](processed/results.json).

The VPC report's **42.5% White figure refers to homicide victims**, using CDC mortality data. The FBI pairing table covers a smaller set of reported single-victim/single-offender cases; it cannot be directly compared with nationwide CDC mortality totals.

## Contents

- [Data sources, definitions, and verification limits](DATA_SOURCES.md)
- [Processed counts and percentage tables](processed/tables.md)
- [Reproducible Python script](scripts/analyze.py)
- [Source snapshot hashes](sources/manifest.json)

## Reproduce

From this folder:

```sh
python3 scripts/analyze.py
```

Requires Python 3.9 or newer. Uses only the Python standard library and bundled source snapshots; no network, account, API key, or external package is required. The script validates the snapshots and rebuilds the Markdown and JSON outputs. Paths resolve relative to the script, so it also works from any working directory.

## Verification status

The primary benchmark is the unmodified **published FBI 2024 Table 6**, transposed to offender rows and victim columns. Its counts and arithmetic have been checked against the included workbook. The detailed matrix with separate Asian, Native, and Pacific Islander categories is **provisional**: a 541-case difference remains after excluding wholly unknown offender demographics. Do not present that reconstruction as a verified reproduction of Table 6.

This folder focuses on 2024. It supersedes the earlier five-year reconstruction for comparisons with the linked VPC report. It preserves the limitations rather than silently replacing or scaling counts.
