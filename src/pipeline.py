from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score, average_precision_score
from common import F1, load_analytic_data, metric_dict, make_lr, fit_cat, pred_cat, b0_predict, make_masks, avg_panel, cluster_boot

def _target_data(ab,target_col,endpoint="IplusR_vs_S"):
    if endpoint=="IplusR_vs_S":
        d=ab[ab[target_col].isin(["S","I","R"])].copy(); d["y"]=d[target_col].isin(["I","R"]).astype(int)
    elif endpoint=="R_vs_S":
        d=ab[ab[target_col].isin(["S","R"])].copy(); d["y"]=(d[target_col]=="R").astype(int)
    else: raise ValueError(endpoint)
    return d

def run_primary(df,cfg,include_catboost=True):
    ab=df[df["antibacterial_model_scope_flag"]==1].copy(); ast_cols=[c for c in df.columns if c.startswith("ast_")]
    seeds=cfg["cv"]["seeds"]; n_splits=int(cfg["cv"]["n_splits"]); targets=cfg["core_targets"]
    train_masks=int(cfg["masking"]["train_masks_per_row"]); test_masks=int(cfg["masking"]["test_masks_per_row"])
    all_seed=[]; all_mean=[]; all_diag=[]; all_splits=[]
    # Keep record-level predictions in memory only. They are never written by this deposit.
    pred_store=[]
    for abx in targets:
        target=f"ast_{abx.lower()}"; other_ast=[c for c in ast_cols if c!=target]; f2=F1+other_ast
        d=_target_data(ab,target,"IplusR_vs_S")
        for seed in seeds:
            parts=[]; sgkf=StratifiedGroupKFold(n_splits=n_splits,shuffle=True,random_state=int(seed))
            for fold,(tr,te) in enumerate(sgkf.split(d,d.y,groups=d.patient_id)):
                train=d.iloc[tr].copy(); test=d.iloc[te].copy(); tep=set(test.patient_id)
                if set(train.patient_id)&tep: raise RuntimeError("patient overlap")
                donors=ab[(~ab.patient_id.isin(tep)) & (ab[target]=="NAV")].copy()
                if len(donors)==0 or set(donors.patient_id)&tep: raise RuntimeError("invalid donor pool")
                all_splits.append({"target":abx,"seed":seed,"fold":fold,"n_train":len(train),"n_test":len(test),"train_patients":train.patient_id.nunique(),"test_patients":test.patient_id.nunique(),"patient_overlap":0,"donor_pool_n":len(donors),"donor_test_patient_overlap":0})
                base=int(seed)*1000+fold*100+sum(map(ord,abx))
                train_m,_=make_masks(train,donors,other_ast,train_masks,np.random.default_rng(base),cfg)
                test_m,diag=make_masks(test,donors,other_ast,test_masks,np.random.default_rng(base+500000),cfg)
                diag["target"]=abx; diag["seed"]=seed; diag["fold"]=fold; all_diag.append(diag)
                p=b0_predict(train,test,cfg); parts.append(pd.DataFrame({"record_id":test.record_id.values,"patient_id":test.patient_id.values,"y":test.y.values,"p":p,"model":"B0"}))
                m=make_lr(F1,seed,cfg); m.fit(train[F1],train.y); p=m.predict_proba(test[F1])[:,1]; parts.append(pd.DataFrame({"record_id":test.record_id.values,"patient_id":test.patient_id.values,"y":test.y.values,"p":p,"model":"LR_F1"}))
                m=make_lr(f2,seed,cfg); m.fit(train[f2],train.y); p=m.predict_proba(test[f2])[:,1]; parts.append(pd.DataFrame({"record_id":test.record_id.values,"patient_id":test.patient_id.values,"y":test.y.values,"p":p,"model":"LR_F2_masked_random_upper_bound"}))
                m=make_lr(f2,seed,cfg); m.fit(train_m[f2],train_m.y); p=m.predict_proba(test_m[f2])[:,1]; z=avg_panel(test_m,p); z["model"]="LR_F2_panel_primary"; parts.append(z)
                if include_catboost:
                    cm=fit_cat(train,F1,seed,cfg); p=pred_cat(cm,test,F1); parts.append(pd.DataFrame({"record_id":test.record_id.values,"patient_id":test.patient_id.values,"y":test.y.values,"p":p,"model":"CatBoost_F1_sensitivity"}))
                    cm=fit_cat(train_m,f2,seed,cfg); p=pred_cat(cm,test_m,f2); z=avg_panel(test_m,p); z["model"]="CatBoost_F2_panel_sensitivity"; parts.append(z)
            s=pd.concat(parts,ignore_index=True); s["target"]=abx; s["seed"]=seed
            for model,g in s.groupby("model"):
                if len(g)!=len(d) or g.record_id.duplicated().any(): raise RuntimeError(f"incomplete OOF: {abx} {seed} {model}")
                all_seed.append({"target":abx,"seed":seed,"model":model,"n_records":len(g),"n_patients":g.patient_id.nunique(),**metric_dict(g.y,g.p)})
            pred_store.append(s)
    seedm=pd.DataFrame(all_seed); pred=pd.concat(pred_store,ignore_index=True); diag=pd.concat(all_diag,ignore_index=True); splits=pd.DataFrame(all_splits)
    meanp=(pred.groupby(["target","model","record_id","patient_id"],as_index=False).agg(y=("y","first"),p=("p","mean"),repetitions=("seed","nunique")))
    if not (meanp.repetitions==len(seeds)).all(): raise RuntimeError("missing repeated OOF prediction")
    rng=np.random.default_rng(int(cfg["bootstrap"]["seed"])); finals=[]
    for (target,model),g in meanp.groupby(["target","model"]):
        finals.append({"target":target,"model":model,"n_records":len(g),"n_patients":g.patient_id.nunique(),**metric_dict(g.y,g.p),**cluster_boot(g,rng,int(cfg["bootstrap"]["replicates"]))})
    finalm=pd.DataFrame(finals)
    stability=(seedm.groupby(["target","model"]).agg(seeds=("seed","nunique"),auroc_mean=("auroc","mean"),auroc_sd=("auroc","std"),auroc_median=("auroc","median"),auroc_min=("auroc","min"),auroc_max=("auroc","max"),auprc_mean=("auprc","mean"),auprc_sd=("auprc","std"),brier_mean=("brier","mean"),brier_sd=("brier","std"),log_loss_mean=("log_loss","mean"),log_loss_sd=("log_loss","std")).reset_index())
    contrasts=[]
    for target in targets:
        for seed in seeds:
            g=seedm[(seedm.target==target)&(seedm.seed==seed)].set_index("model")
            b0=float(g.loc["B0","auroc"]); f1=float(g.loc["LR_F1","auroc"]); panel=float(g.loc["LR_F2_panel_primary","auroc"]); upper=float(g.loc["LR_F2_masked_random_upper_bound","auroc"])
            contrasts.append({
                "target":target,"seed":seed,"B0_auroc":b0,"LR_F1_auroc":f1,
                "LR_F2_panel_primary_auroc":panel,"LR_F2_masked_random_upper_bound_auroc":upper,
                "best_non_AST_auroc":max(b0,f1),"incremental_panel_F2_auroc":panel-max(b0,f1),
                "masked_random_optimism_gap":upper-panel,
                "masked_random_minus_panel_auprc":float(g.loc["LR_F2_masked_random_upper_bound","auprc"]-g.loc["LR_F2_panel_primary","auprc"]),
                "masked_random_minus_panel_brier":float(g.loc["LR_F2_masked_random_upper_bound","brier"]-g.loc["LR_F2_panel_primary","brier"]),
                "masked_random_minus_panel_log_loss":float(g.loc["LR_F2_masked_random_upper_bound","log_loss"]-g.loc["LR_F2_panel_primary","log_loss"])
            })
    contrasts=pd.DataFrame(contrasts)
    contrast_summary=(contrasts.groupby("target").agg(
        incremental_auroc_mean=("incremental_panel_F2_auroc","mean"),
        incremental_auroc_sd=("incremental_panel_F2_auroc","std"),
        incremental_auroc_median=("incremental_panel_F2_auroc","median"),
        incremental_auroc_min=("incremental_panel_F2_auroc","min"),
        incremental_auroc_max=("incremental_panel_F2_auroc","max"),
        positive_seed_count=("incremental_panel_F2_auroc",lambda s:int((s>0).sum())),
        optimism_gap_mean=("masked_random_optimism_gap","mean"),
        optimism_gap_median=("masked_random_optimism_gap","median"),
        auprc_optimism_mean=("masked_random_minus_panel_auprc","mean"),
        brier_difference_mean=("masked_random_minus_panel_brier","mean"),
        log_loss_difference_mean=("masked_random_minus_panel_log_loss","mean")
    ).reset_index())
    panel_info=(diag.groupby("target").agg(mean_visible_other_ast=("retained_other_ast","mean"),median_visible_other_ast=("retained_other_ast","median"),zero_visible_fraction=("retained_other_ast",lambda s:float((s==0).mean())),organism_match_fraction=("match_level",lambda s:float((s=="organism").mean())),gram_match_fraction=("match_level",lambda s:float((s=="gram").mean())),global_match_fraction=("match_level",lambda s:float((s=="global").mean()))).reset_index())
    return {"seed_metrics":seedm,"final_metrics":finalm,"stability":stability,"contrasts_seedwise":contrasts,"contrast_summary":contrast_summary,"panel_info":panel_info,"mean_predictions":meanp,"splits":splits}

def run_baselines(df,cfg):
    # Corrected W2 baseline suite: B0, LR-F1 and masked-random/original-panel LR-F2 over 9 targets.
    ab=df[df["antibacterial_model_scope_flag"]==1].copy(); ast_cols=[c for c in df.columns if c.startswith("ast_")]
    rows=[]; counts=[]
    for abx in cfg["all_baseline_targets"]:
        target=f"ast_{abx.lower()}"; other_ast=[c for c in ast_cols if c!=target]; f2=F1+other_ast; d=_target_data(ab,target,"IplusR_vs_S")
        vc=ab[target].value_counts(dropna=False)
        counts.append({"target":abx,"tier":"core" if abx in cfg["core_targets"] else ("secondary" if abx=="LVX" else "exploratory"),"S":int(vc.get("S",0)),"I":int(vc.get("I",0)),"R":int(vc.get("R",0)),"NAV":int(vc.get("NAV",0)),"known_SIR":len(d),"labelled_patients":d.patient_id.nunique(),"non_susceptible_n":int(d.y.sum()),"non_susceptible_prevalence":float(d.y.mean())})
        for seed in cfg["cv"]["seeds"]:
            parts={m:[] for m in ["B0","LR_F1","LR_F2_masked_random_upper_bound"]}; sgkf=StratifiedGroupKFold(n_splits=int(cfg["cv"]["n_splits"]),shuffle=True,random_state=int(seed))
            for tr,te in sgkf.split(d,d.y,groups=d.patient_id):
                train=d.iloc[tr].copy(); test=d.iloc[te].copy()
                if set(train.patient_id)&set(test.patient_id): raise RuntimeError("patient overlap")
                parts["B0"].append(pd.DataFrame({"y":test.y.values,"p":b0_predict(train,test,cfg)}))
                m=make_lr(F1,seed,cfg); m.fit(train[F1],train.y); parts["LR_F1"].append(pd.DataFrame({"y":test.y.values,"p":m.predict_proba(test[F1])[:,1]}))
                m=make_lr(f2,seed,cfg); m.fit(train[f2],train.y); parts["LR_F2_masked_random_upper_bound"].append(pd.DataFrame({"y":test.y.values,"p":m.predict_proba(test[f2])[:,1]}))
            for model,ps in parts.items():
                g=pd.concat(ps,ignore_index=True); rows.append({"target":abx,"seed":seed,"model":model,"n_records":len(g),**metric_dict(g.y,g.p)})
    return pd.DataFrame(rows),pd.DataFrame(counts)

def run_model_selection(primary):
    seedm=primary["seed_metrics"]; rows=[]
    pairs=[("F1","LR_F1","CatBoost_F1_sensitivity"),("realistic_panel_F2","LR_F2_panel_primary","CatBoost_F2_panel_sensitivity")]
    if not set([p[2] for p in pairs]).issubset(seedm.model.unique()): return pd.DataFrame(),pd.DataFrame()
    for target in sorted(seedm.target.unique()):
        for seed in sorted(seedm.seed.unique()):
            for fs,lrn,catn in pairs:
                g=seedm[(seedm.target==target)&(seedm.seed==seed)].set_index("model"); lr=g.loc[lrn]; cat=g.loc[catn]
                rows.append({"target":target,"seed":seed,"feature_set":fs,"CatBoost_minus_LR_auroc":float(cat.auroc-lr.auroc),"CatBoost_minus_LR_auprc":float(cat.auprc-lr.auprc),"CatBoost_minus_LR_brier":float(cat.brier-lr.brier),"CatBoost_minus_LR_log_loss":float(cat.log_loss-lr.log_loss),"CatBoost_AUROC_win":bool(cat.auroc>lr.auroc),"CatBoost_Brier_win":bool(cat.brier<lr.brier)})
    comp=pd.DataFrame(rows)
    target=(comp.groupby(["target","feature_set"]).agg(comparisons=("seed","count"),CatBoost_AUROC_win_count=("CatBoost_AUROC_win","sum"),CatBoost_Brier_win_count=("CatBoost_Brier_win","sum"),CatBoost_minus_LR_auroc_mean=("CatBoost_minus_LR_auroc","mean"),CatBoost_minus_LR_auroc_sd=("CatBoost_minus_LR_auroc","std"),CatBoost_minus_LR_auroc_median=("CatBoost_minus_LR_auroc","median"),CatBoost_minus_LR_auroc_min=("CatBoost_minus_LR_auroc","min"),CatBoost_minus_LR_auroc_max=("CatBoost_minus_LR_auroc","max"),CatBoost_minus_LR_auprc_mean=("CatBoost_minus_LR_auprc","mean"),CatBoost_minus_LR_brier_mean=("CatBoost_minus_LR_brier","mean"),CatBoost_minus_LR_log_loss_mean=("CatBoost_minus_LR_log_loss","mean")).reset_index())
    overall=(comp.groupby("feature_set").agg(comparisons=("seed","count"),CatBoost_AUROC_win_count=("CatBoost_AUROC_win","sum"),CatBoost_Brier_win_count=("CatBoost_Brier_win","sum"),CatBoost_minus_LR_auroc_mean=("CatBoost_minus_LR_auroc","mean"),CatBoost_minus_LR_auroc_median=("CatBoost_minus_LR_auroc","median"),CatBoost_minus_LR_auprc_mean=("CatBoost_minus_LR_auprc","mean"),CatBoost_minus_LR_brier_mean=("CatBoost_minus_LR_brier","mean"),CatBoost_minus_LR_log_loss_mean=("CatBoost_minus_LR_log_loss","mean")).reset_index())
    return target,overall

def run_endpoint_sensitivity(df,cfg):
    # Reconstruct primary S/I/R split and mask RNG, then exclude target-I rows, preserving the locked design.
    ab=df[df["antibacterial_model_scope_flag"]==1].copy(); ast_cols=[c for c in df.columns if c.startswith("ast_")]; seed_rows=[]; pred_store=[]
    for abx in cfg["core_targets"]:
        target=f"ast_{abx.lower()}"; other_ast=[c for c in ast_cols if c!=target]; f2=F1+other_ast
        full=_target_data(ab,target,"IplusR_vs_S")
        for seed in cfg["cv"]["seeds"]:
            sgkf=StratifiedGroupKFold(n_splits=int(cfg["cv"]["n_splits"]),shuffle=True,random_state=int(seed)); parts=[]
            for fold,(tr,te) in enumerate(sgkf.split(full,full.y,groups=full.patient_id)):
                train0=full.iloc[tr].copy(); test0=full.iloc[te].copy(); tep=set(test0.patient_id); donors=ab[(~ab.patient_id.isin(tep))&(ab[target]=="NAV")].copy()
                base=int(seed)*1000+fold*100+sum(map(ord,abx))
                # Generate primary mask streams first on all S/I/R rows.
                train_m0,_=make_masks(train0,donors,other_ast,int(cfg["masking"]["train_masks_per_row"]),np.random.default_rng(base),cfg)
                test_m0,_=make_masks(test0,donors,other_ast,int(cfg["masking"]["test_masks_per_row"]),np.random.default_rng(base+500000),cfg)
                # Then exclude target-I rows and recode R vs S.
                train=train0[train0[target].isin(["S","R"])].copy(); train["y"]=(train[target]=="R").astype(int)
                test=test0[test0[target].isin(["S","R"])].copy(); test["y"]=(test[target]=="R").astype(int)
                train_m=train_m0[train_m0[target].isin(["S","R"])].copy(); train_m["y"]=(train_m[target]=="R").astype(int)
                test_m=test_m0[test_m0[target].isin(["S","R"])].copy(); test_m["y"]=(test_m[target]=="R").astype(int)
                m=make_lr(f2,seed,cfg); m.fit(train_m[f2],train_m.y); p=m.predict_proba(test_m[f2])[:,1]; z=avg_panel(test_m,p); parts.append(z)
            s=pd.concat(parts,ignore_index=True); s["target"]=abx; s["seed"]=seed; pred_store.append(s); seed_rows.append({"target":abx,"seed":seed,**metric_dict(s.y,s.p)})
    pred=pd.concat(pred_store,ignore_index=True); meanp=(pred.groupby(["target","record_id","patient_id"],as_index=False).agg(y=("y","first"),p=("p","mean")))
    rows=[]
    for target,g in meanp.groupby("target"): rows.append({"target":target,**metric_dict(g.y,g.p)})
    return pd.DataFrame(seed_rows),pd.DataFrame(rows)

def run_origin_robustness(df,cfg,primary):
    ab=df[df["antibacterial_model_scope_flag"]==1].copy(); ast_cols=[c for c in df.columns if c.startswith("ast_")]; rows=[]
    seedm=primary["seed_metrics"]
    for abx in cfg["core_targets"]:
        target=f"ast_{abx.lower()}"; other_ast=[c for c in ast_cols if c!=target]; f2=F1+other_ast; d=_target_data(ab,target,"IplusR_vs_S")
        primary_auc=float(seedm[(seedm.target==abx)&(seedm.model=="LR_F2_panel_primary")].auroc.mean()); primary_brier=float(seedm[(seedm.target==abx)&(seedm.model=="LR_F2_panel_primary")].brier.mean())
        for held in cfg["robustness"]["held_out_codes"]:
            test=d[d.infection_origin_code==held].copy(); test_patients=set(test.patient_id); train=d[(d.infection_origin_code!=held)&(~d.patient_id.isin(test_patients))].copy(); donors=ab[(ab.infection_origin_code!=held)&(~ab.patient_id.isin(test_patients))&(ab[target]=="NAV")].copy()
            if set(train.patient_id)&test_patients: raise RuntimeError("origin holdout patient leakage")
            base=130000+int(held)*10000+sum(map(ord,abx)); trainm,_=make_masks(train,donors,other_ast,int(cfg["masking"]["train_masks_per_row"]),np.random.default_rng(base),cfg); testm,_=make_masks(test,donors,other_ast,int(cfg["masking"]["test_masks_per_row"]),np.random.default_rng(base+500000),cfg)
            m=make_lr(f2,int(cfg["robustness"]["seed"]),cfg); m.fit(trainm[f2],trainm.y); agg=avg_panel(testm,m.predict_proba(testm[f2])[:,1]); mm=metric_dict(agg.y,agg.p)
            rows.append({"target":abx,"held_out_infection_origin_code":held,"train_records":len(train),"test_records":len(test),"train_patients":train.patient_id.nunique(),"test_patients":test.patient_id.nunique(),"patient_overlap":0,"donor_records":len(donors),**mm,"primary_repeated_CV_mean_auroc":primary_auc,"primary_repeated_CV_mean_brier":primary_brier,"auroc_delta_origin_holdout_minus_primary":mm["auroc"]-primary_auc,"brier_delta_origin_holdout_minus_primary":mm["brier"]-primary_brier})
    return pd.DataFrame(rows)

def performance_by_organism(df,primary,cfg):
    meanp=primary["mean_predictions"]; p=meanp[meanp.model=="LR_F2_panel_primary"].merge(df[["record_id","organism_code"]],on="record_id",how="left",validate="many_to_one"); rows=[]; gate=cfg["stratified_reporting"]["organism"]
    for (target,org),g in p.groupby(["target","organism_code"],dropna=False):
        y=g.y.to_numpy(int); pr=g.p.to_numpy(float); n=len(g); pos=int(y.sum()); neg=n-pos; reportable=n>=int(gate["min_n"]) and pos>=int(gate["min_class_n"]) and neg>=int(gate["min_class_n"])
        rows.append({"target":target,"organism_code":org,"n":n,"n_patients":g.patient_id.nunique(),"non_susceptible_n":pos,"susceptible_n":neg,"non_susceptible_prevalence":float(y.mean()),"brier":float(((pr-y)**2).mean()),"auroc":float(roc_auc_score(y,pr)) if pos and neg else np.nan,"auprc":float(average_precision_score(y,pr)) if pos else np.nan,"reportable_flag":reportable,"reportability_reason":"adequate_sample" if reportable else f"requires n>={gate['min_n']}, pos>={gate['min_class_n']}, neg>={gate['min_class_n']}"})
    return pd.DataFrame(rows)
