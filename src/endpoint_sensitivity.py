from pathlib import Path
import argparse
from common import load_analytic_data, load_config
from pipeline import run_endpoint_sensitivity

def main():
    ap=argparse.ArgumentParser(description='Locked R-versus-S endpoint sensitivity; target I excluded after reconstructing primary folds/masks.')
    ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); ap.add_argument('--out',default='outputs/reproduced')
    a=ap.parse_args(); cfg=load_config(Path(a.config)); df=load_analytic_data(Path(a.data)); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    seed,final=run_endpoint_sensitivity(df,cfg); final.to_csv(out/'R_vs_S_endpoint_sensitivity_summary.csv',index=False)
    print('Endpoint-sensitivity aggregate summary written to',out)
if __name__=='__main__': main()
