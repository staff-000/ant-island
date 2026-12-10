#!/usr/bin/env python3
"""Rebuild the 2024 analysis from bundled snapshots; Python 3.9+, stdlib only."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'sources'
PROCESSED = ROOT / 'processed'
NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RACES = ['B', 'W', 'A', 'I', 'P', 'U']
LABELS = ['Black', 'White', 'Asian', 'American Indian/Alaska Native',
          'Native Hawaiian/Other Pacific Islander', 'Unknown']


def read_published():
    with ZipFile(SOURCES / 'fbi-table-6-2024.xlsx') as archive:
        strings = [''.join(e.itertext()) for e in
                   ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        cells = {}
        sheet = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
        for cell in sheet.findall('.//s:c', NS):
            value = cell.find('s:v', NS)
            if value is not None:
                cells[cell.attrib['r']] = (strings[int(value.text)]
                    if cell.attrib.get('t') == 's' else value.text)
        for row in range(7, 11):
            assert sum(int(cells[f'{c}{row}']) for c in 'CDEF') == int(cells[f'B{row}'])
        # Original: victim rows, offender columns. Requested: offender rows.
        matrix = [[int(cells[f'{c}{r}']) for r in [8, 7, 9, 10]]
                  for c in ['D', 'C', 'E', 'F']]
        metadata = archive.read('docProps/core.xml').decode()
        assert '2025-05-01T10:56:19Z' in metadata
    assert sum(map(sum, matrix)) == 7979
    return matrix


def read_master():
    with ZipFile(SOURCES / 'shr-2024.zip') as archive:
        raw = archive.read('shr-2024.txt')
    assert hashlib.sha256(raw).hexdigest() == 'b4625154fe9c17d75196fa219eea6977ad12a763aab5385ef744e3bc7240ad3f'
    rows = raw.decode('ascii').splitlines()
    assert all(len(r) == 268 and r[13:15] == '24' for r in rows)
    # Positions are documented as 1-based in DATA_SOURCES.md.
    selected = [r for r in rows if r[12] != '0' and r[70] == 'A'
                and r[74] == 'A' and r[89:91] not in ('80', '81')]
    assert all(r[92:98] == '000000' for r in selected)
    assert all(r[78] in RACES and r[83] in RACES for r in selected)
    keys = [(r[3:10], r[31:61], r[61:63], r[71:74]) for r in selected]
    assert len(set(keys)) == len(keys)
    counts = Counter((r[83], r[78]) for r in selected)
    matrix = [[counts[o, v] for v in RACES] for o in RACES]
    unknown = sum(r[80:82] == '00' and r[82:84] == 'UU'
                  and r[84] in ('U', ' ') for r in selected)
    assert len(selected) == 9021 and unknown == 501
    return matrix, unknown


def summarize(labels, matrix):
    rows = list(map(sum, matrix))
    cols = [sum(r[j] for r in matrix) for j in range(len(labels))]
    total = sum(rows)
    assert total == sum(cols)
    row_pct = [[n / rows[i] * 100 for n in r] for i, r in enumerate(matrix)]
    col_pct = [[n / cols[j] * 100 for j, n in enumerate(r)] for r in matrix]
    assert all(abs(sum(r) - 100) < 1e-9 for r in row_pct)
    assert all(abs(sum(r[j] for r in col_pct) - 100) < 1e-9 for j in range(len(labels)))
    return dict(labels=labels, counts=matrix, row_totals=rows, column_totals=cols,
                total=total, percent_all_cases=[[n / total * 100 for n in r] for r in matrix],
                row_percent=row_pct, column_percent=col_pct)


def md_matrix(data, mode='counts'):
    labels = data['labels']
    header = ['Offender ↓ / Victim →'] + labels + (['Total'] if mode in ('counts', 'percent_all_cases') else [])
    lines = ['| ' + ' | '.join(header) + ' |', '| ' + ' | '.join(['---'] + ['---:'] * (len(header)-1)) + ' |']
    for i, values in enumerate(data[mode]):
        values = list(values)
        if mode == 'counts': values += [data['row_totals'][i]]
        if mode == 'percent_all_cases': values += [data['row_totals'][i] / data['total'] * 100]
        fmt = (lambda n: f'{n:,}') if mode == 'counts' else (lambda n: f'{n:.2f}%')
        lines.append('| ' + ' | '.join([labels[i]] + [fmt(n) for n in values]) + ' |')
    if mode in ('counts', 'percent_all_cases'):
        values = data['column_totals'] + [data['total']]
        if mode == 'percent_all_cases': values = [v / data['total'] * 100 for v in values]
        lines.append('| ' + ' | '.join(['Total'] + [fmt(n) for n in values]) + ' |')
    return '\n'.join(lines)


def main():
    manifest = json.loads((SOURCES / 'manifest.json').read_text())
    for name, expected in manifest['sha256'].items():
        assert hashlib.sha256((SOURCES / name).read_bytes()).hexdigest() == expected, name
    published = summarize(['Black', 'White', 'Other', 'Unknown'], read_published())
    matrix, unknown = read_master()
    provisional = summarize(LABELS, matrix)
    vpc = json.loads((SOURCES / 'vpc-table-1-2024.json').read_text())
    assert sum(vpc['victim_counts']) == vpc['total'] == 20162
    assert [round(n / vpc['total'] * 100, 1) for n in vpc['victim_counts']] == vpc['published_shares_percent']
    reconciliation = dict(master_cases=9021, all_offender_demographics_unknown=unknown,
        after_unknown_exclusion=9021-unknown, published_cases=7979,
        remaining_difference=9021-unknown-7979, status='unresolved')
    result = dict(year=2024, orientation='offender rows; victim columns', vpc_cdc=vpc,
        published_fbi=published, provisional_master=provisional, reconciliation=reconciliation)
    PROCESSED.mkdir(exist_ok=True)
    (PROCESSED / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    report = ['# 2024 U.S. homicide: processed tables',
        'Generated by `python3 scripts/analyze.py`. Source definitions and limitations: [DATA_SOURCES.md](../DATA_SOURCES.md).',
        '## VPC / CDC victim totals',
        'These are victims. The White share of 42.5% does not describe offender race. VPC counts were transcribed from its report, not independently extracted from CDC.']
    cdc_lines = ['| Victim race | Victims | Share of 20,162 |', '| --- | ---: | ---: |']
    for label, n in zip(vpc['victim_labels'], vpc['victim_counts']):
        cdc_lines.append(f'| {label} | {n:,} | {n / 20162 * 100:.1f}% |')
    cdc_lines.append('| Total | 20,162 | 100.0% |')
    report += ['\n'.join(cdc_lines), '## Published FBI benchmark: counts',
        'Single victim/single offender, 7,979 reported cases. “Other” combines Asian, American Indian/Alaska Native, and Native Hawaiian/Other Pacific Islander.',
        md_matrix(published), '## Published FBI: percentage of all 7,979 cases',
        md_matrix(published, 'percent_all_cases'), '## Published FBI: percentages within each offender race',
        'Each row sums to 100% before rounding, including unknown victim race.', md_matrix(published, 'row_percent'),
        '## Published FBI: percentages within each victim race',
        'Each column sums to 100% before rounding, including unknown offender race.', md_matrix(published, 'column_percent'),
        '## Interpretation',
        '- White victims: 3,840 / 7,979 = 48.13% of the FBI subset; VPC / CDC: 8,565 / 20,162 = 42.48%, shown as 42.5%.',
        '- White offenders: 3,445 / 7,979 = 43.18% of all included FBI cases, or 3,445 / 7,603 = 45.31% among cases with known offender race.',
        '- Coverage, homicide definitions, source dates, and single-person case restrictions differ. Do not scale the FBI matrix to CDC totals.',
        '- These records do not establish convictions, population-adjusted risks, or racial motives.',
        '## Detailed master-file reconstruction: PROVISIONAL',
        'This separate-race matrix does not reproduce the published benchmark. It must remain labeled provisional.',
        md_matrix(provisional), '## Reconciliation audit',
        '9,021 master-file cases − 501 with all offender demographics unknown = 8,520; 8,520 − 7,979 published cases = **541 cases unresolved**.',
        'Known-race cells also differ: published vs master White/White 2,968 vs 3,155; Black/Black 3,137 vs 3,374. Unknown exclusion alone cannot reconcile them.',
        'The published workbook was last modified May 1, 2025; the master snapshot was retrieved December 10, 2026. Revisions or differing inclusion rules are possible explanations, not established causes.',
        'Checks passed: source hashes, record lengths/year, race codes, zero additional victims/offenders, unique incident keys, published row totals, matrix totals, VPC shares, and row/column percentage denominators.',
        'Percentages are rounded independently; displayed values may not sum exactly to 100%.']
    (PROCESSED / 'tables.md').write_text('\n\n'.join(report) + '\n')
    print('Generated processed/results.json and processed/tables.md; validation passed.')


if __name__ == '__main__':
    main()
