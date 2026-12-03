from pathlib import Path
import argparse
import pandas as pd

FILES = [
    'T1_dataset_summary.csv',
    'T2_performance_core_abx.csv',
    'T3_robustness_summary.csv',
    'S1_performance_by_organism.csv',
    'S2_endpoint_sensitivity_R_vs_S.csv',
    'S3_all_target_feasibility_counts.csv',
    'W3_LR_vs_CatBoost_target_summary.csv',
    'W3_LR_vs_CatBoost_overall_summary.csv',
]

def main():
    ap=argparse.ArgumentParser(description='Compare regenerated aggregate outputs with deposited reference tables.')
    ap.add_argument('--reproduced', default='outputs/reproduced')
    ap.add_argument('--reference', default='outputs/reference')
    ap.add_argument('--rtol', type=float, default=1e-5)
    ap.add_argument('--atol', type=float, default=1e-5)
    a=ap.parse_args()
    failures=[]
    for name in FILES:
        rp=Path(a.reproduced)/name; fp=Path(a.reference)/name
        if not rp.exists():
            failures.append(f'{name}: reproduced file missing'); continue
        if not fp.exists():
            failures.append(f'{name}: reference file missing'); continue
        r=pd.read_csv(rp); f=pd.read_csv(fp)
        # Compare exact public table schema (including unexpected columns).
        missing=[c for c in f.columns if c not in r.columns]
        extra=[c for c in r.columns if c not in f.columns]
        if missing or extra:
            failures.append(f'{name}: missing columns {missing}, unexpected columns {extra}'); continue
        common=list(f.columns)
        r=r[common].copy(); f=f[common].copy()
        # Stable sort by all non-numeric columns, then by remaining columns where possible.
        keys=[c for c in common if not pd.api.types.is_numeric_dtype(f[c])]
        if keys:
            r=r.sort_values(keys,kind='stable').reset_index(drop=True)
            f=f.sort_values(keys,kind='stable').reset_index(drop=True)
        try:
            pd.testing.assert_frame_equal(r,f,check_dtype=False,check_exact=False,rtol=a.rtol,atol=a.atol)
            print('PASS',name)
        except AssertionError as e:
            failures.append(f'{name}: {e}')
    if failures:
        print('\nREFERENCE COMPARISON FAILURES:')
        for x in failures: print('-',x)
        raise SystemExit(1)
    print('\nALL REFERENCE AGGREGATE TABLES MATCH WITHIN TOLERANCE.')

if __name__=='__main__': main()
