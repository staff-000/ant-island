# Data sources and methodology

## 1. VPC report / CDC mortality totals

- Report: [Black Homicide Victimization in the United States: An Analysis of 2024 Homicide Data](https://vpc.org/publication/black-homicide-victimization-in-the-united-states-an-analysis-of-2024-homicide-data/), Violence Policy Center, July 14, 2026.
- Table 1 supplies the homicide victim counts used here: Black 10,533; White 8,565; American Indian/Alaska Native 366; Asian 337; more than one race 361; total 20,162.
- VPC attributes these figures to [CDC WISQARS](https://wisqars.cdc.gov/reports), accessed April 2026. This analysis checked and transcribed the VPC table on December 10, 2026; it did **not** independently query CDC.
- Snapshot: `sources/vpc-table-1-2024.json`. Counts were manually transcribed, with provenance retained.
- VPC endnotes 3–6: race includes Hispanic and non-Hispanic ethnicities; “Asian” includes Native Hawaiian and Pacific Islander victims. The report's rates are age-adjusted; this analysis uses counts and shares only.
- 8,565 / 20,162 = 42.48%, rounded to 42.5%. This is the share of **victims**, not the share of crimes committed by White offenders. Displayed one-decimal category shares sum to 100.1% because of rounding.

## 2. Published FBI pairing table: primary benchmark

- Publisher: FBI Uniform Crime Reporting Program, *Crime in the United States, 2024*, Expanded Homicide Data Table 6, “Race, Sex, and Ethnicity of Victim by Race, Sex, and Ethnicity of Offender, 2024,” single victim/single offender.
- [CDE Documents & Downloads](https://cde.ucr.cjis.gov/LATEST/webapp/#/pages/downloads): Crime in the United States → 2024 → Expanded Homicide Data.
- [Download endpoint](https://cde.ucr.cjis.gov/LATEST/s3/signedurl?key=cius/2024/expanded-homicide-2024.zip), key `cius/2024/expanded-homicide-2024.zip`.
- Extracted original filename: `CIUS_Expanded_Homicide_Data_Table_6_Single_Victim_Single_Offender_2024.xlsx`.
- Included unmodified as `sources/fbi-table-6-2024.xlsx`; retrieved December 10, 2026. Workbook metadata: modified May 1, 2025, 10:56:19 UTC. Metadata is not a verified public release date.
- Original victim rows A7:A10 and offender columns C:F are transposed into offender rows. The script uses the original numeric cells, not rounded percentages or third-party charts.
- Total: 7,979 included cases. “Other” combines American Indian/Alaska Native, Asian, and Native Hawaiian/Other Pacific Islander; multiracial is unavailable as a distinct category. “Other/Other” cannot establish same-race killing.
- These are police-reported offenders, not necessarily convicted persons. The table describes a selected case subset, not all U.S. homicide deaths or all crimes.

## 3. FBI SHR master file: provisional detailed reconstruction

- [Download endpoint](https://cde.ucr.cjis.gov/LATEST/s3/signedurl?key=master_files/shr/shr-2024.zip), key `master_files/shr/shr-2024.zip`.
- Included original archive: `sources/shr-2024.zip`, containing `shr-2024.txt`; retrieved December 10, 2026.
- Text SHA-256: `b4625154fe9c17d75196fa219eea6977ad12a763aab5385ef744e3bc7240ad3f`.
- [FBI fixed-width record guide](https://cde.ucr.cjis.gov/LATEST/s3/signedurl?key=master_files/shr/shr-help.zip), “SHR Record Layout 1980 to current.pdf.” Its scanned 1990 layout predates the modern separation of Asian and Pacific Islander codes. Modern race labels are checked against the [2025 FBI NIBRS User Manual](https://fbibiospecs.fbi.gov/biometric-specifications-1-1/crime-and-law-enforcement-statistics-unit-document-review/nibrs-user-manual-version-2025-0.pdf), data elements 28 and 39.

The parser uses these **one-based positions**:

| Position | Field and treatment |
| --- | --- |
| 13 | Division; exclude 0 (territories/possessions), retaining 50 states and DC |
| 14–15 | Year; require 24 |
| 71 | Homicide type; require A (murder/nonnegligent manslaughter) |
| 75 | Situation; require A (single victim/single offender) |
| 79 | Victim race |
| 81–85 | Offender age, sex, race, ethnicity; used to identify wholly unknown demographics |
| 84 | Offender race |
| 90–91 | Circumstance; exclude 80/81 (justifiable homicide) |
| 93–98 | Additional victim/offender counts; require 000000 |

Race codes: B Black; W White; A Asian; I American Indian/Alaska Native; P Native Hawaiian/Other Pacific Islander; U Unknown. Each selected record contributes once. Uniqueness is checked with short ORI, agency name/state text, month, and incident number: short ORI alone can collide between distinct agency types.

### Unresolved reconciliation

| Step | Cases |
| --- | ---: |
| Master-file single-victim/single-offender subset | 9,021 |
| Remove wholly unknown offender demographics | −501 |
| Remaining master-file subset | 8,520 |
| Published Table 6 | 7,979 |
| **Unreconciled difference** | **541** |

Wholly unknown means age 00, sex U, race U, ethnicity U or blank. This exclusion is an audit scenario, not a claim that the 2024 publication uses precisely this rule. Known-race cells also differ: White/White 2,968 published versus 3,155 reconstructed; Black/Black 3,137 versus 3,374. Different snapshot dates or inclusion rules may contribute, but the cause remains unverified. The separate-race reconstruction must remain labeled **provisional**.

## Percentage denominators and comparison limits

- Percentage of all cases: each cell / 7,979 for the published benchmark; totals use the same denominator.
- Row percentage: each cell / its offender-race row total, including unknown victim race.
- Column percentage: each cell / its victim-race column total, including unknown offender race.
- White-offender share among known offender races: 3,445 / (7,979 − 376) = 45.31%.
- CDC mortality records and FBI submitted crime reports differ in coverage and classification. The FBI subset further excludes multiple-victim/multiple-offender situations. Never rescale the pairing matrix to CDC victim totals.
- White and other race categories include Hispanic ethnicity. Race labels do not establish motive. Counts are not population-adjusted risks or convictions.

## Snapshot integrity and refresh

`sources/manifest.json` records SHA-256 hashes of every bundled input. The script verifies them before calculating results. The default run does not download changing remote data. To study a newer snapshot, preserve these inputs and document a new vintage separately; updated downloads can legitimately differ from this result.

The CDE endpoints return JSON mapping the requested key to a temporary signed download URL. Retrieve that URL promptly; signed URLs expire. Do not commit temporary signed URLs or credentials. The stable endpoints above remain the provenance links.

FBI material is U.S. federal government data. The VPC snapshot contains attributed factual counts only; it does not reproduce the report's narrative or artwork. No blanket license is asserted over third-party sources.
