from pathlib import Path
import argparse
from common import load_analytic_data, load_config
from pipeline import run_primary, run_model_selection

def main():
    ap=argparse.ArgumentParser(description='Reproduce aggregate LR-versus-CatBoost model-selection summaries.')
    ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); ap.add_argument('--out',default='outputs/reproduced')
    a=ap.parse_args(); cfg=load_config(Path(a.config)); df=load_analytic_data(Path(a.data)); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    primary=run_primary(df,cfg,include_catboost=True); target,overall=run_model_selection(primary)
    target.to_csv(out/'W3_LR_vs_CatBoost_target_summary.csv',index=False); overall.to_csv(out/'W3_LR_vs_CatBoost_overall_summary.csv',index=False)
    print('W3 aggregate model-selection summaries written to',out)
if __name__=='__main__': main()
