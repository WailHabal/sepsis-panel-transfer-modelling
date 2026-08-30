from pathlib import Path
import argparse
from common import load_analytic_data, load_config
from pipeline import run_baselines

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); ap.add_argument('--out',default='outputs/reproduced'); a=ap.parse_args(); cfg=load_config(Path(a.config)); df=load_analytic_data(Path(a.data)); out=Path(a.out); out.mkdir(parents=True,exist_ok=True); m,c=run_baselines(df,cfg); m.to_csv(out/'W2_seed_level_metrics.csv',index=False); c.to_csv(out/'S3_all_target_feasibility_counts.csv',index=False)
if __name__=='__main__': main()
