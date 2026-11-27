# -*- coding: utf-8 -*-
"""Reproduces the Anomaly Detection Lab notebook (Grand Marina) locally with sklearn.
Deterministic (seed 42). Prints all experiment tables, saves 2 plots + the model."""
import numpy as np, pandas as pd, time, os, json, joblib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import precision_score, recall_score, f1_score
import warnings; warnings.filterwarnings("ignore")
np.random.seed(42)
HERE=os.path.dirname(os.path.abspath(__file__)); SHOTS=os.path.join(os.path.dirname(HERE),"Screenshots"); os.makedirs(SHOTS,exist_ok=True)

N_NORMAL, N_ANOMALY = 1000, 50
normal_pressure=np.random.uniform(58.0,62.0,N_NORMAL)
normal_flow=np.clip(normal_pressure*0.85+np.random.normal(0,1.5,N_NORMAL),45.0,55.0)
normal_gate=np.random.uniform(42.0,48.0,N_NORMAL)
n_each=N_ANOMALY//5
ap1,af1,ag1=np.random.uniform(63,70,n_each),np.random.uniform(48,55,n_each),np.random.uniform(42,48,n_each)
ap2,af2,ag2=np.random.uniform(50,57,n_each),np.random.uniform(48,55,n_each),np.random.uniform(42,48,n_each)
ap3,af3,ag3=np.full(n_each,60.0),np.full(n_each,51.0),np.full(n_each,45.0)
ap4,af4,ag4=np.random.uniform(58,62,n_each),np.random.uniform(56,65,n_each),np.random.uniform(42,48,n_each)
ap5,af5,ag5=np.random.uniform(58,62,n_each),np.random.uniform(33,44,n_each),np.random.uniform(42,48,n_each)
all_p=np.concatenate([normal_pressure,ap1,ap2,ap3,ap4,ap5])
all_f=np.concatenate([normal_flow,af1,af2,af3,af4,af5])
all_g=np.concatenate([normal_gate,ag1,ag2,ag3,ag4,ag5])
labels=np.concatenate([np.ones(N_NORMAL),-np.ones(N_ANOMALY)])
X=np.column_stack([all_p,all_f,all_g])
idx=np.random.permutation(len(X)); X=X[idx]; labels=labels[idx]

def ev(true,pred):
    tb=(true==-1).astype(int); pb=(pred==-1).astype(int)
    return dict(precision=precision_score(tb,pb,zero_division=0),recall=recall_score(tb,pb,zero_division=0),
               f1=f1_score(tb,pb,zero_division=0),tp=int(((pb==1)&(tb==1)).sum()),fp=int(((pb==1)&(tb==0)).sum()),
               fn=int(((pb==0)&(tb==1)).sum()),tn=int(((pb==0)&(tb==0)).sum()))

out=[]
def P(s=""): out.append(s); print(s)

P(f"Dataset: {len(X)} points | {(labels==1).sum():.0f} normal | {(labels==-1).sum():.0f} anomaly")

# Baseline
m=IsolationForest(contamination=0.05,random_state=42); t0=time.time(); m.fit(X); train_time=time.time()-t0
preds=m.predict(X); scores=m.decision_function(X)
base=ev(labels,preds)
P(f"\nBASELINE IsolationForest(contamination=0.05): detected={int((preds==-1).sum())} "
  f"TP={base['tp']} FP={base['fp']} FN={base['fn']} | P={base['precision']:.3f} R={base['recall']:.3f} F1={base['f1']:.3f} | train {train_time:.3f}s")

# Section 4 contamination sweep
P("\nCONTAMINATION SWEEP:"); P(f"{'cont':>6} | {'det':>4} | {'P':>6} | {'R':>6} | {'F1':>6}")
cont={}
for c in [0.01,0.03,0.05,0.1,0.2]:
    mm=IsolationForest(contamination=c,random_state=42); mm.fit(X); pp=mm.predict(X); e=ev(labels,pp)
    cont[c]=e; P(f"{c:>6.2f} | {int((pp==-1).sum()):>4} | {e['precision']:>6.3f} | {e['recall']:>6.3f} | {e['f1']:>6.3f}")
best_c=max(cont,key=lambda k:cont[k]['f1']); P(f"Best contamination by F1: {best_c} (F1={cont[best_c]['f1']:.3f})")

# Section 5 n_estimators
P("\nN_ESTIMATORS SWEEP:"); P(f"{'n_est':>6} | {'P':>6} | {'R':>6} | {'F1':>6} | {'time':>7}")
est={}
for n in [50,100,200,500]:
    mm=IsolationForest(contamination=0.05,n_estimators=n,random_state=42); t=time.time(); mm.fit(X); tt=time.time()-t
    e=ev(labels,mm.predict(X)); est[n]=dict(e,time=tt); P(f"{n:>6} | {e['precision']:>6.3f} | {e['recall']:>6.3f} | {e['f1']:>6.3f} | {tt:>6.3f}s")
best_n=max(est,key=lambda k:est[k]['f1']); P(f"Best n_estimators by F1: {best_n} (F1={est[best_n]['f1']:.3f})")

# Section 6 max_samples
P("\nMAX_SAMPLES SWEEP:"); P(f"{'max_s':>6} | {'P':>6} | {'R':>6} | {'F1':>6}")
ms={}
for s in ['auto',64,128,256]:
    mm=IsolationForest(contamination=0.05,max_samples=s,random_state=42); mm.fit(X); e=ev(labels,mm.predict(X))
    ms[str(s)]=e; P(f"{str(s):>6} | {e['precision']:>6.3f} | {e['recall']:>6.3f} | {e['f1']:>6.3f}")
best_s=max(ms,key=lambda k:ms[k]['f1']); P(f"Best max_samples by F1: {best_s} (F1={ms[best_s]['f1']:.3f})")

# Section 7 best vs default
default_model=IsolationForest(contamination=0.05,random_state=42); default_model.fit(X); dres=ev(labels,default_model.predict(X))
best_model=IsolationForest(contamination=best_c,n_estimators=best_n,max_samples=(best_s if best_s=='auto' else int(best_s)),random_state=42)
best_model.fit(X); bres=ev(labels,best_model.predict(X))
P(f"\nBEST CONFIG: contamination={best_c}, n_estimators={best_n}, max_samples={best_s}")
P(f"{'metric':<10} | {'default':>8} | {'best':>8} | {'change':>8}")
for k in ['precision','recall','f1']:
    ch=bres[k]-dres[k]; P(f"{k:<10} | {dres[k]:>8.3f} | {bres[k]:>8.3f} | {('+' if ch>=0 else '')}{ch:>7.3f}")

# Section 8 LOF
P("\nLOF n_neighbors SWEEP:"); P(f"{'n_nbr':>6} | {'P':>6} | {'R':>6} | {'F1':>6} | {'time':>7}")
lof={}
for n in [10,20,50]:
    l=LocalOutlierFactor(n_neighbors=n,contamination=0.05); t=time.time(); pp=l.fit_predict(X); tt=time.time()-t
    e=ev(labels,pp); lof[n]=dict(e,time=tt); P(f"{n:>6} | {e['precision']:>6.3f} | {e['recall']:>6.3f} | {e['f1']:>6.3f} | {tt:>6.3f}s")
best_lofn=max(lof,key=lambda k:lof[k]['f1']); P(f"Best LOF n_neighbors by F1: {best_lofn} (F1={lof[best_lofn]['f1']:.3f})")

# Head to head
P("\nHEAD-TO-HEAD  IF(best) vs LOF(best):")
P(f"{'metric':<16} | {'IF':>8} | {'LOF':>8}")
P(f"{'Precision':<16} | {bres['precision']:>8.3f} | {lof[best_lofn]['precision']:>8.3f}")
P(f"{'Recall':<16} | {bres['recall']:>8.3f} | {lof[best_lofn]['recall']:>8.3f}")
P(f"{'F1':<16} | {bres['f1']:>8.3f} | {lof[best_lofn]['f1']:>8.3f}")
P(f"{'Train time':<16} | {train_time:>7.3f}s | {lof[best_lofn]['time']:>7.3f}s")
P(f"{'Real-time score':<16} | {'Yes':>8} | {'No':>8}")
P("Winner by F1: "+("Isolation Forest" if bres['f1']>=lof[best_lofn]['f1'] else "LOF"))

# One-Class SVM
sc=StandardScaler(); Xs=sc.fit_transform(X)
svm=OneClassSVM(nu=0.05,kernel='rbf',gamma='scale'); t=time.time(); svm.fit(Xs); svm_t=time.time()-t
sres=ev(labels,svm.predict(Xs))
P(f"\nTHREE-WAY  IF | LOF | SVM")
P(f"{'Precision':<12} | {bres['precision']:>6.3f} | {lof[best_lofn]['precision']:>6.3f} | {sres['precision']:>6.3f}")
P(f"{'Recall':<12} | {bres['recall']:>6.3f} | {lof[best_lofn]['recall']:>6.3f} | {sres['recall']:>6.3f}")
P(f"{'F1':<12} | {bres['f1']:>6.3f} | {lof[best_lofn]['f1']:>6.3f} | {sres['f1']:>6.3f}")

# Export model
joblib.dump(best_model, os.path.join(HERE,"anomaly_model.joblib"))
tp=np.array([[60.0,50.0,45.0]]); P(f"\nExported anomaly_model.joblib | test [60,50,45] -> {'Normal' if best_model.predict(tp)[0]==1 else 'ANOMALY'} (score {best_model.decision_function(tp)[0]:.3f})")

# Plots
nm=labels==1; am=labels==-1; pn=preds==1; pa=preds==-1
fig,ax=plt.subplots(1,2,figsize=(14,5))
ax[0].scatter(X[nm,0],X[nm,1],c='steelblue',s=10,alpha=.5,label='Normal'); ax[0].scatter(X[am,0],X[am,1],c='red',s=30,marker='x',label='Actual anomaly')
ax[0].set_title('Ground Truth'); ax[0].set_xlabel('Pressure (PSI)'); ax[0].set_ylabel('Flow (LPM)'); ax[0].legend(); ax[0].grid(alpha=.3)
ax[1].scatter(X[pn,0],X[pn,1],c='steelblue',s=10,alpha=.5,label='Predicted normal'); ax[1].scatter(X[pa,0],X[pa,1],c='red',s=30,marker='x',label='Predicted anomaly')
ax[1].set_title('Isolation Forest Predictions'); ax[1].set_xlabel('Pressure (PSI)'); ax[1].set_ylabel('Flow (LPM)'); ax[1].legend(); ax[1].grid(alpha=.3)
plt.tight_layout(); fig.savefig(os.path.join(SHOTS,"p8_scatter.png"),dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(9,4.5))
ax.hist(scores[nm],bins=40,alpha=.6,color='steelblue',label='Normal'); ax.hist(scores[am],bins=20,alpha=.6,color='red',label='Anomalies')
ax.axvline(0,color='black',ls='--',label='Decision boundary'); ax.set_xlabel('Anomaly score (lower = more anomalous)'); ax.set_ylabel('Count'); ax.set_title('Anomaly Score Distribution'); ax.legend(); ax.grid(alpha=.3)
plt.tight_layout(); fig.savefig(os.path.join(SHOTS,"p8_scores.png"),dpi=110); plt.close(fig)

json.dump(dict(base=base,cont={str(k):v for k,v in cont.items()},est={str(k):v for k,v in est.items()},
          ms=ms,default=dres,best=bres,best_cfg=dict(contamination=best_c,n_estimators=best_n,max_samples=best_s),
          lof={str(k):v for k,v in lof.items()},best_lofn=best_lofn,svm=sres,train_time=train_time,svm_time=svm_t),
          open(os.path.join(HERE,"results.json"),"w"),indent=2)
open(os.path.join(HERE,"results.txt"),"w",encoding="utf-8").write("\n".join(out))
print("\n[done] wrote results.txt, results.json, plots, anomaly_model.joblib")
