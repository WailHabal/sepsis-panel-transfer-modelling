from __future__ import annotations
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
from common import load_analytic_data, load_config
from pipeline import run_baselines, run_primary, run_model_selection, run_endpoint_sensitivity, run_origin_robustness, performance_by_organism

def main():
    ap=argparse.ArgumentParser(description='Reproduce aggregate susceptibility-modelling and panel-transfer results')
    ap.add_argument('--data',required=True,help='Path to governed analytic CSV (not included in repository)')
    ap.add_argument('--config',default='config/modelling_config.json')
    ap.add_argument('--out',default=None)
    ap.add_argument('--skip-catboost',action='store_true',help='Smoke test only; full reported model-family comparison requires CatBoost')
    a=ap.parse_args(); cfg=load_config(Path(a.config)); out=Path(a.out or cfg['output_dir']); out.mkdir(parents=True,exist_ok=True); df=load_analytic_data(Path(a.data))
    print('1/6 W2 baselines'); base,counts=run_baselines(df,cfg)
    print('2/6 primary masked-random vs realistic panel-transfer evaluation'); primary=run_primary(df,cfg,include_catboost=not a.skip_catboost)
    print('3/6 model-family selection summaries'); w3_target,w3_overall=run_model_selection(primary)
    print('4/6 locked R-vs-S endpoint sensitivity'); rs_seed,rs_final=run_endpoint_sensitivity(df,cfg)
    print('5/6 leave-one-origin-code-out robustness'); origin=run_origin_robustness(df,cfg,primary)
    print('6/6 aggregate tables'); org=performance_by_organism(df,primary,cfg)

    # T1 aggregate dataset summary (no row-level data written)
    t1=[]
    def add(section,item,count,detail=''): t1.append({'section':section,'item':str(item),'count':int(count),'detail':detail})
    add('overall','all_records',len(df)); add('overall','study_derived_patients',df.patient_id.nunique()); add('overall','antibacterial_scope_records',int((df.antibacterial_model_scope_flag==1).sum()))
    for _,r in counts[counts.target.isin(cfg['core_targets'])].iterrows(): add('antibiotic_labels',r.target,r.known_SIR,f"S={int(r.S)}; I={int(r.I)}; R={int(r.R)}; NAV={int(r.NAV)}; non_susceptible_prevalence={float(r.non_susceptible_prevalence):.4f}")
    for field,section in [('organism_code','top_organism_code'),('sample_code','sample_code'),('department_code','department_code'),('infection_origin_code','infection_origin_code')]:
        for val,c in df[field].value_counts(dropna=False).head(15).items():
            # Public T1 contains no individual coded-category rows with fewer than 5 records.
            if int(c) < 5:
                continue
            detail = 'Source laboratory code retained; see the manuscript/data dictionary for clinical labels' if field in ('department_code','infection_origin_code') else ''
            if field == 'sample_code' and val == 'sa':
                detail = 'Aerobic blood-culture bottle (hospital-confirmed code)'
            elif field == 'sample_code' and val == 'se':
                detail = 'Anaerobic blood-culture bottle (hospital-confirmed code)'
            add(section,val,c,detail)
    pd.DataFrame(t1).to_csv(out/'T1_dataset_summary.csv',index=False)

    # T2
    seedm=primary['seed_metrics']; finalm=primary['final_metrics']; cs=primary['contrast_summary']; rows=[]
    rs_map=rs_final.set_index('target')
    for abx in cfg['core_targets']:
        cnt=counts[counts.target==abx].iloc[0]
        def mm(model,metric): return float(seedm[(seedm.target==abx)&(seedm.model==model)][metric].mean())
        f=finalm[(finalm.target==abx)&(finalm.model=='LR_F2_panel_primary')].iloc[0]; c=cs[cs.target==abx].iloc[0]; rs=rs_map.loc[abx]
        rows.append({'abx':abx,'n_labeled':int(cnt.known_SIR),'n_patients':int(cnt.labelled_patients),'label_prevalence_non_susceptible':float(cnt.non_susceptible_prevalence),'B0_auroc_mean_5seeds':mm('B0','auroc'),'B0_auprc_mean_5seeds':mm('B0','auprc'),'LR_F1_auroc_mean_5seeds':mm('LR_F1','auroc'),'LR_F1_auprc_mean_5seeds':mm('LR_F1','auprc'),'LR_F1_brier_mean_5seeds':mm('LR_F1','brier'),'Primary_LR_F2_panel_auroc_mean_5seeds':mm('LR_F2_panel_primary','auroc'),'Primary_LR_F2_panel_auprc_mean_5seeds':mm('LR_F2_panel_primary','auprc'),'Primary_LR_F2_panel_brier_mean_5seeds':mm('LR_F2_panel_primary','brier'),'Primary_LR_F2_panel_final_auroc_mean_prediction':float(f.auroc),'Primary_auroc_patient_bootstrap_low95':float(f.auroc_ci_low),'Primary_auroc_patient_bootstrap_high95':float(f.auroc_ci_high),'Primary_auprc_final_mean_prediction':float(f.auprc),'Primary_brier_final_mean_prediction':float(f.brier),'median_incremental_AUROC_vs_best_non_AST':float(c.incremental_auroc_median),'positive_incremental_seeds':int(c.positive_seed_count),'R_vs_S_sensitivity_AUROC':float(rs.auroc),'R_vs_S_minus_primary_AUROC':float(rs.auroc-f.auroc)})
    pd.DataFrame(rows).to_csv(out/'T2_performance_core_abx.csv',index=False)

    # S2 sensitivity comparison
    s2=[]
    for abx in cfg['core_targets']:
        f=finalm[(finalm.target==abx)&(finalm.model=='LR_F2_panel_primary')].iloc[0]; rs=rs_map.loc[abx]
        s2.append({'target':abx,'IplusR_vs_S_auroc':float(f.auroc),'IplusR_vs_S_auprc':float(f.auprc),'IplusR_vs_S_brier':float(f.brier),'R_vs_S_auroc':float(rs.auroc),'R_vs_S_auprc':float(rs.auprc),'R_vs_S_brier':float(rs.brier),'auroc_change_RvsS_minus_primary':float(rs.auroc-f.auroc)})
    pd.DataFrame(s2).to_csv(out/'S2_endpoint_sensitivity_R_vs_S.csv',index=False)
    counts.to_csv(out/'S3_all_target_feasibility_counts.csv',index=False)
    # The public organism-specific performance table retains only reportable strata.
    org.loc[org['reportable_flag'] == True].to_csv(out/'S1_performance_by_organism.csv',index=False)

    # T3
    stab=primary['stability']; stab=stab[stab.model=='LR_F2_panel_primary'].drop(columns=['model']).copy(); orig=(origin.groupby('target').agg(origin_holdout_auroc_mean=('auroc','mean'),origin_holdout_auroc_min=('auroc','min'),origin_holdout_auroc_max=('auroc','max'),mean_delta=('auroc_delta_origin_holdout_minus_primary','mean'),worst_delta=('auroc_delta_origin_holdout_minus_primary','min')).reset_index()); real=cs[['target','optimism_gap_mean','optimism_gap_median','auprc_optimism_mean','brier_difference_mean']].rename(columns={'optimism_gap_mean':'auroc_optimism_mean','optimism_gap_median':'auroc_optimism_median'}); t3=stab.merge(orig,on='target').merge(real,on='target')
    for held in cfg['robustness']['held_out_codes']:
        g=origin[origin.held_out_infection_origin_code==held][['target','auroc','auprc','brier','test_records','test_patients']].rename(columns={'auroc':f'origin{held}_holdout_auroc','auprc':f'origin{held}_holdout_auprc','brier':f'origin{held}_holdout_brier','test_records':f'origin{held}_test_records','test_patients':f'origin{held}_test_patients'}); t3=t3.merge(g,on='target')
    t3['temporal_validation_status']='deferred'; t3['backup_robustness']='leave-one-infection-origin-code-out'; t3.to_csv(out/'T3_robustness_summary.csv',index=False)

    primary['contrast_summary'].to_csv(out/'panel_transfer_contrast_summary.csv',index=False); primary['panel_info'].to_csv(out/'panel_information_summary.csv',index=False)
    if len(w3_target): w3_target.to_csv(out/'W3_LR_vs_CatBoost_target_summary.csv',index=False); w3_overall.to_csv(out/'W3_LR_vs_CatBoost_overall_summary.csv',index=False)
    # Aggregate seed-level metrics are safe but kept in reproduced/ only; no record-level predictions are written.
    seedm.to_csv(out/'aggregate_seed_level_model_metrics.csv',index=False)
    print('Complete. No record-level prediction file was written. Output:',out)

if __name__=='__main__': main()
