import sys,sqlite3,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import het_breuschpagan
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score,brier_score_loss
ROOT=Path(__file__).resolve().parents[1]
with sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+'?mode=ro',uri=True) as con:
    raw=pd.read_sql_query((ROOT/'queries/trips.sql').read_text(),con)
    verify=pd.read_sql_query((ROOT/'queries/verify.sql').read_text(),con).set_index('segment')
    count=con.execute('select count(*) from trips').fetchone()[0]
assert len(raw)==count and raw.trip_id.is_unique
raw['segment']=np.where(raw.pickup.str.lower()=='airport','Airport','Non-airport')
completed=raw[raw.status=='completed'].copy(); final=raw[raw.status.isin(['completed','cancelled'])].copy()
assert completed.total_fare.notna().all() and (completed.distance_km>0).all()
assert raw[['pickup','dropoff','hour']].notna().all().all()
completed['fare_per_km']=completed.total_fare/completed.distance_km
final['cancelled']=(final.status=='cancelled').astype(int)
summary=completed.groupby('segment').agg(completed=('trip_id','size'),fare=('total_fare','mean'),fare_per_km=('fare_per_km','mean'),distance=('distance_km','mean'))
summary['cancellation_rate']=final.groupby('segment').cancelled.mean(); summary['final_requests']=final.groupby('segment').size()
for col in verify.columns: np.testing.assert_allclose(summary[col],verify[col],rtol=1e-10)
base={'n':len(completed),'mean':completed.total_fare.mean(),'sd':completed.total_fare.std()}; assert (base['n'],round(base['mean'],2),round(base['sd'],2))==(16827,35.93,26.44)
results={'baseline':base,'raw':count,'status':raw.status.value_counts().to_dict(),'summary':summary.reset_index().to_dict('records'),'verification':verify.reset_index().to_dict('records')}
for col in ['total_fare','fare_per_km']:
    a=completed.loc[completed.segment=='Airport',col]; b=completed.loc[completed.segment=='Non-airport',col]; t=stats.ttest_ind(a,b,equal_var=False); ci=t.confidence_interval(); results[col]={'difference':a.mean()-b.mean(),'t':t.statistic,'p':t.pvalue,'ci':[ci.low,ci.high],'df':t.df,'sd_airport':a.std(),'sd_other':b.std()}
ct=pd.crosstab(final.segment,final.cancelled); chi,p,df,expected=stats.chi2_contingency(ct,correction=False);results['chi']={'stat':chi,'p':p,'df':df,'min_expected':expected.min(),'counts':ct.values.tolist(),'difference':summary.loc['Airport','cancellation_rate']-summary.loc['Non-airport','cancellation_rate']}
# Categorical hour avoids imposing a linear clock effect; destination assumed known at booking.
formula='C(pickup)+C(dropoff)+C(hour)'
for name,frame,target in [('linear',completed,'total_fare'),('logistic',final,'cancelled')]:
    train,test=train_test_split(frame,test_size=.2,random_state=42,stratify=frame.cancelled if name=='logistic' else None)
    model=(smf.ols(target+'~'+formula,train).fit(cov_type='HC3') if name=='linear' else smf.logit(target+'~'+formula,train).fit(disp=False))
    pred=model.predict(test); y=test[target]; out={'train':len(train),'test':len(test),'parameters':len(model.params),'coefficients':model.params.to_dict(),'pvalues':model.pvalues.to_dict()}
    if name=='linear': out.update(r2=model.rsquared,rmse=float(np.sqrt(np.mean((y-pred)**2))),baseline_rmse=float(np.sqrt(np.mean((y-train[target].mean())**2))),mae=float(np.mean(abs(y-pred))),bp_p=het_breuschpagan(model.resid,model.model.exog)[1],negative_predictions=int((pred<0).sum()))
    else: out.update(auc=roc_auc_score(y,pred),brier=brier_score_loss(y,pred),baseline_brier=brier_score_loss(y,np.repeat(train[target].mean(),len(y))),converged=model.mle_retvals['converged'],events=int(train.cancelled.sum()))
    results[name]=out
    grid=pd.MultiIndex.from_product([sorted(raw.pickup.unique()),sorted(raw.dropoff.unique()),range(24)],names=['pickup','dropoff','hour']).to_frame(index=False); grid['prediction']=model.predict(grid); grid['observed_train']=grid.merge(train.groupby(['pickup','dropoff','hour']).size().rename('n').reset_index(),how='left')['n'].fillna(0).astype(int);grid.to_csv(ROOT/f'data/{name}_predictions.csv',index=False)
(ROOT/'data/results.json').write_text(json.dumps(results,indent=2,default=lambda x:x.item()))
print(json.dumps({k:v for k,v in results.items() if k not in ['linear','logistic']},indent=2,default=lambda x:x.item()));print({k:{a:b for a,b in results[k].items() if a not in ['coefficients','pvalues']} for k in ['linear','logistic']})
