from pathlib import Path
import argparse
from common import load_analytic_data, load_config
from pipeline import run_primary, run_origin_robustness

def main():
    ap=argparse.ArgumentParser(description='Run the public robustness component only; surveillance is intentionally excluded.')
    ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); ap.add_argument('--out',default='outputs/reproduced')
    a=ap.parse_args(); cfg=load_config(Path(a.config)); df=load_analytic_data(Path(a.data)); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    primary=run_primary(df,cfg,include_catboost=False); origin=run_origin_robustness(df,cfg,primary)
    origin.groupby('target').agg(origin_holdout_auroc_mean=('auroc','mean'),origin_holdout_auroc_min=('auroc','min'),origin_holdout_auroc_max=('auroc','max')).reset_index().to_csv(out/'W4_origin_holdout_summary.csv',index=False)
    print('W4 robustness-only aggregate summary written to',out)
if __name__=='__main__': main()
