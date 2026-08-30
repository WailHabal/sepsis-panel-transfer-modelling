from pathlib import Path
import argparse
from common import load_analytic_data, load_config
from pipeline import run_primary

def main():
    ap=argparse.ArgumentParser(description='Primary patient-safe masked-random versus realistic panel-transfer evaluation.')
    ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); ap.add_argument('--out',default='outputs/reproduced')
    ap.add_argument('--skip-catboost',action='store_true')
    a=ap.parse_args(); cfg=load_config(Path(a.config)); df=load_analytic_data(Path(a.data)); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    r=run_primary(df,cfg,include_catboost=not a.skip_catboost)
    r['stability'].to_csv(out/'primary_model_stability_summary.csv',index=False)
    r['contrast_summary'].to_csv(out/'panel_transfer_contrast_summary.csv',index=False)
    r['panel_info'].to_csv(out/'panel_information_summary.csv',index=False)
    print('Primary aggregate outputs written to',out)
if __name__=='__main__': main()
