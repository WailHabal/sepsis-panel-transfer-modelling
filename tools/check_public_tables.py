#!/usr/bin/env python3
"""Validate public reference table reporting gates and basic arithmetic."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]/'outputs/reference'
def read(name):
    with (root/name).open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))
s1=read('S1_performance_by_organism.csv')
t1=read('T1_dataset_summary.csv')
assert len(s1)>0, 'S1 unexpectedly empty'
assert all(row['reportable_flag'].lower()=='true' and int(row['n'])>=20 and int(row['non_susceptible_n'])>=5 and int(row['susceptible_n'])>=5 for row in s1), 'S1 reporting gate failed'
assert all(int(row['count'])>=5 for row in t1 if row['section'] in ('top_organism_code','sample_code','department_code','infection_origin_code')), 'T1 coded-category threshold failed'
assert {row['item']:int(row['count']) for row in t1 if row['section']=='overall'}=={'all_records':404,'study_derived_patients':341,'antibacterial_scope_records':390}, 'unexpected overall source counts'
assert len({(row['target'],row['organism_code']) for row in s1})==len(s1), 'duplicate target-organism rows in S1'
print(f'PASS: S1 has {len(s1)} reportable rows; T1 has {len(t1)} rows; source totals unchanged')
