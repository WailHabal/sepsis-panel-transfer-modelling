# W1 is represented by the end-to-end grouped-CV machinery in pipeline.py.
# For the public modelling deposit, the substantive reproducible comparison starts at W2/primary evaluation.
from pathlib import Path
import argparse, json
from common import load_analytic_data, load_config, F1, make_lr, metric_dict
from sklearn.model_selection import StratifiedGroupKFold

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--data',required=True); ap.add_argument('--config',default='config/modelling_config.json'); a=ap.parse_args(); cfg=load_config(Path(a.config)); df=load_analytic_data(Path(a.data)); ab=df[df.antibacterial_model_scope_flag==1].copy(); target='ast_sxt'; d=ab[ab[target].isin(['S','I','R'])].copy(); d['y']=d[target].isin(['I','R']).astype(int); sgkf=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=13); tr,te=next(iter(sgkf.split(d,d.y,groups=d.patient_id))); train=d.iloc[tr]; test=d.iloc[te]; assert not(set(train.patient_id)&set(test.patient_id)); m=make_lr(F1,13,cfg); m.fit(train[F1],train.y); print(json.dumps(metric_dict(test.y,m.predict_proba(test[F1])[:,1]),indent=2))
if __name__=='__main__': main()
