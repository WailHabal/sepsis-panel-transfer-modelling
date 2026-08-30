from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, log_loss
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

F1 = ["age","sex_code","culture_site_code","infection_origin_code","department_code","gram_code","organism_code","sample_code","qsofa_clean"]
NUMERIC = ["age","qsofa_clean"]
AST_STATES = {"S","I","R","NAV"}

def load_config(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))

def load_analytic_data(path: Path) -> pd.DataFrame:
    df=pd.read_csv(path)
    required={"record_id","patient_id","qsofa_raw","antibacterial_model_scope_flag",*F1[:-1]}
    required |= {f"ast_{x.lower()}" for x in ["SXT","CIP","GEN","CTX","CLI","CAZ","TZP","LVX","MEM"]}
    missing=sorted(required-set(df.columns))
    if missing: raise ValueError(f"Missing required columns: {missing}")
    if df["patient_id"].isna().any(): raise ValueError("patient_id contains missing values")
    ast_cols=[c for c in df.columns if c.startswith("ast_")]
    bad={}
    for c in ast_cols:
        vals=set(df[c].dropna().astype(str).unique())
        diff=vals-AST_STATES
        if diff: bad[c]=sorted(diff)
    if bad: raise ValueError(f"Unexpected AST states: {bad}")
    q=pd.to_numeric(df["qsofa_raw"],errors="coerce")
    df["qsofa_clean"]=q.where(q.between(0,3),np.nan)
    return df

def metric_dict(y,p):
    y=np.asarray(y,dtype=int); p=np.clip(np.asarray(p,float),1e-6,1-1e-6)
    return {"auroc":float(roc_auc_score(y,p)),"auprc":float(average_precision_score(y,p)),"brier":float(brier_score_loss(y,p)),"log_loss":float(log_loss(y,p))}

def make_lr(features, seed, cfg):
    nums=[c for c in NUMERIC if c in features]
    cats=[c for c in features if c not in nums]
    trans=[]
    if nums:
        trans.append(("num",Pipeline([("imp",SimpleImputer(strategy="median")),("scale",StandardScaler())]),nums))
    if cats:
        trans.append(("cat",Pipeline([("imp",SimpleImputer(strategy="most_frequent")),("oh",OneHotEncoder(handle_unknown="ignore"))]),cats))
    pars=cfg["models"]["logistic_regression"]
    return Pipeline([("pre",ColumnTransformer(trans,remainder="drop")),("model",LogisticRegression(max_iter=int(pars["max_iter"]),solver=pars["solver"],random_state=int(seed)))])

def prepare_cat(df,features):
    X=df[features].copy(); cats=[]
    for c in features:
        if c in NUMERIC: X[c]=pd.to_numeric(X[c],errors="coerce")
        else: X[c]=X[c].fillna("__MISSING__").astype(str); cats.append(c)
    return X,cats

def fit_cat(df,features,seed,cfg):
    try:
        from catboost import CatBoostClassifier
    except ImportError as e:
        raise ImportError("CatBoost is required for the model-family sensitivity analysis") from e
    X,cats=prepare_cat(df,features); pars=cfg["models"]["catboost"]
    m=CatBoostClassifier(iterations=int(pars["iterations"]),depth=int(pars["depth"]),learning_rate=float(pars["learning_rate"]),l2_leaf_reg=float(pars["l2_leaf_reg"]),loss_function=pars["loss_function"],random_seed=int(seed),verbose=False,allow_writing_files=bool(pars["allow_writing_files"]),thread_count=int(pars["thread_count"]))
    m.fit(X,df["y"].astype(int),cat_features=cats)
    return m

def pred_cat(model,df,features):
    X,_=prepare_cat(df,features); return model.predict_proba(X)[:,1]

def b0_predict(train,test,cfg):
    global_rate=float(train["y"].mean()); min_n=int(cfg["B0"]["minimum_organism_training_n"])
    stats=train.groupby("organism_code",dropna=False)["y"].agg(["count","mean"]); out=[]
    for x in test["organism_code"]:
        try:
            r=stats.loc[x]; out.append(float(r["mean"]) if int(r["count"])>=min_n else global_rate)
        except Exception: out.append(global_rate)
    return np.asarray(out)

def donor_pool(rec,donors,cfg):
    m=cfg["masking"]
    if pd.notna(rec["organism_code"]):
        p=donors[donors["organism_code"]==rec["organism_code"]]
        if len(p)>=int(m["same_organism_min_donors"]): return p,"organism"
    if pd.notna(rec["gram_code"]):
        p=donors[donors["gram_code"]==rec["gram_code"]]
        if len(p)>=int(m["same_gram_min_donors"]): return p,"gram"
    return donors,"global"

def make_masks(rows,donors,other_ast,n_masks,rng,cfg):
    outs=[]; diags=[]
    for _,rec in rows.iterrows():
        pool,level=donor_pool(rec,donors,cfg)
        if len(pool)==0: raise RuntimeError("No eligible target-NAV panel donor")
        for rep,j in enumerate(rng.integers(0,len(pool),size=int(n_masks))):
            donor=pool.iloc[int(j)]; out=rec.copy(); retained=0
            for c in other_ast:
                if donor[c] in ("S","I","R") and rec[c] in ("S","I","R"): retained+=1
                else: out[c]="NAV"
            out["mask_rep"]=rep; outs.append(out)
            diags.append({"rep":rep,"match_level":level,"retained_other_ast":retained})
    return pd.DataFrame(outs),pd.DataFrame(diags)

def avg_panel(masked,p):
    x=pd.DataFrame({"record_id":masked["record_id"].values,"patient_id":masked["patient_id"].values,"y":masked["y"].values,"p":p})
    return x.groupby(["record_id","patient_id"],as_index=False).agg(y=("y","first"),p=("p","mean"))

def cluster_boot(g,rng,n_boot):
    patients=g["patient_id"].drop_duplicates().to_numpy(); vals={k:[] for k in ["auroc","auprc","brier","log_loss"]}
    groups={pid:g[g.patient_id==pid] for pid in patients}
    for _ in range(int(n_boot)):
        sampled=rng.choice(patients,size=len(patients),replace=True)
        b=pd.concat([groups[pid] for pid in sampled],ignore_index=True)
        if b.y.nunique()<2: continue
        m=metric_dict(b.y,b.p)
        for k in vals: vals[k].append(m[k])
    out={"bootstrap_valid_n":len(vals["auroc"])}
    for k,v in vals.items(): out[f"{k}_ci_low"]=float(np.quantile(v,.025)); out[f"{k}_ci_high"]=float(np.quantile(v,.975))
    return out
