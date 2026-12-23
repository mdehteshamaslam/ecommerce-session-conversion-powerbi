"""Reproduce the fact/dimension tables, data quality checks and offline dashboard."""
import hashlib,json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/online_shoppers_intention.csv'
OUT=ROOT/'data/clean';OUT.mkdir(exist_ok=True,parents=True)
raw=pd.read_csv(RAW)
columns=['Administrative','Administrative_Duration','Informational','Informational_Duration','ProductRelated','ProductRelated_Duration','BounceRates','ExitRates','PageValues','SpecialDay','Month','OperatingSystems','Browser','Region','TrafficType','VisitorType','Weekend','Revenue']
assert raw.columns.tolist()==columns
# Fail closed on unexpected missingness or type; no imputation in this snapshot.
assert not raw.isna().any().any()
d=raw.copy()
count_cols=['Administrative','Informational','ProductRelated','OperatingSystems','Browser','Region','TrafficType']
float_cols=['Administrative_Duration','Informational_Duration','ProductRelated_Duration','BounceRates','ExitRates','PageValues','SpecialDay']
for c in count_cols+float_cols:
    d[c]=pd.to_numeric(d[c],errors='raise')
    assert d[c].ge(0).all()
for c in count_cols:
    assert (d[c] % 1 == 0).all()
    d[c]=d[c].astype(int)
for c in ['BounceRates','ExitRates','SpecialDay']:assert d[c].between(0,1).all()
for c in ['OperatingSystems','Browser','Region','TrafficType']:assert d[c].ge(1).all()
for c in ['Weekend','Revenue']:
    assert set(d[c].unique())=={False,True}
months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
norm_month=d.Month.str.strip().replace({'June':'Jun'})
assert set(norm_month).issubset(months)
d['MonthNumber']=norm_month.map({m:i+1 for i,m in enumerate(months)}).astype(int)
visitor={'Returning_Visitor':'Returning','New_Visitor':'New','Other':'Other'}
assert set(d.VisitorType)==set(visitor)
d['VisitorSegment']=d.VisitorType.map(visitor)
d['DayType']=d.Weekend.map({False:'Weekday',True:'Weekend'})
d['Purchased']=d.Revenue.astype(int)
d['SourceRowID']=range(1,len(d)+1) # artificial source row reference only; not a user ID
d['RepeatVectorFlag']=raw.duplicated(keep='first').astype(int)
d['RepeatedGroupFlag']=raw.duplicated(keep=False).astype(int)
bins=[-1,0,5,15,30,60,float('inf')]
bands=['0','1–5','6–15','16–30','31–60','61+']
d['PageBand']=pd.cut(d.ProductRelated,bins,labels=bands).astype(str)
d['PageBandOrder']=d.PageBand.map({b:i+1 for i,b in enumerate(bands)}).astype(int)
def fence(c):
    q1,q3=d[c].quantile([.25,.75]);return float(q3+1.5*(q3-q1))
pf=fence('ProductRelated');df=fence('ProductRelated_Duration')
d['HighProductPageFlag']=(d.ProductRelated>pf).astype(int);d['HighProductDurationFlag']=(d.ProductRelated_Duration>df).astype(int)
d['NoProductPagePurchaseFlag']=((d.ProductRelated==0)&(d.Purchased==1)).astype(int)
fact=d[['SourceRowID','MonthNumber','VisitorSegment','DayType','TrafficType','OperatingSystems','Browser','Region','Administrative','Administrative_Duration','Informational','Informational_Duration','ProductRelated','ProductRelated_Duration','BounceRates','ExitRates','PageValues','SpecialDay','Purchased','RepeatVectorFlag','RepeatedGroupFlag','PageBandOrder','HighProductPageFlag','HighProductDurationFlag','NoProductPagePurchaseFlag']].copy()
fact.rename(columns={'OperatingSystems':'OSCode','Browser':'BrowserCode','Region':'RegionCode','TrafficType':'TrafficCode','Administrative_Duration':'AdministrativeDuration','Informational_Duration':'InformationalDuration','ProductRelated':'ProductPages','ProductRelated_Duration':'ProductDuration','BounceRates':'BounceRate','ExitRates':'ExitRate','PageValues':'PageValue','SpecialDay':'SpecialDayScore'},inplace=True)
fact.to_csv(OUT/'FactSessions.csv',index=False)
dimmonth=pd.DataFrame({'MonthNumber':range(1,13),'MonthName':months})
dimmonth.to_csv(OUT/'DimMonth.csv',index=False)
pd.DataFrame({'VisitorSegment':['Returning','New','Other']}).to_csv(OUT/'DimVisitor.csv',index=False)
pd.DataFrame({'DayType':['Weekday','Weekend']}).to_csv(OUT/'DimDay.csv',index=False)
pd.DataFrame({'TrafficCode':sorted(fact.TrafficCode.unique()),'TrafficLabel':['Code '+str(c) for c in sorted(fact.TrafficCode.unique())]}).to_csv(OUT/'DimTraffic.csv',index=False)
pd.DataFrame({'PageBandOrder':range(1,7),'PageBand':bands}).to_csv(OUT/'DimEngagement.csv',index=False)
assert fact.SourceRowID.is_unique and fact.isna().sum().sum()==0
assert len(fact)==len(raw)==12330 and fact.Purchased.sum()==int(raw.Revenue.sum())==1908
assert fact.MonthNumber.isin(dimmonth.MonthNumber).all()
assert set(fact.VisitorSegment)=={'Returning','New','Other'}
assert set(fact.DayType)=={'Weekday','Weekend'}
assert set(fact.PageBandOrder)==set(range(1,7))
assert fact.TrafficCode.isin(pd.read_csv(OUT/'DimTraffic.csv').TrafficCode).all()
sensitivity=fact[fact.RepeatVectorFlag==0]
audit={'retrieved':'2026-12-23','raw_sha256':hashlib.sha256(RAW.read_bytes()).hexdigest(),'raw_rows':len(raw),'clean_rows':len(fact),'raw_columns':len(raw.columns),'clean_fact_columns':len(fact.columns),'raw_null_cells':int(raw.isna().sum().sum()),'clean_null_cells':int(fact.isna().sum().sum()),'raw_exact_repeat_vectors_after_first':int(raw.duplicated().sum()),'raw_rows_in_repeated_vector_groups':int(raw.duplicated(keep=False).sum()),'clean_flagged_repeat_vectors_after_first':int(fact.RepeatVectorFlag.sum()),'clean_duplicate_surrogate_keys':int(fact.SourceRowID.duplicated().sum()),'purchased_sessions':int(fact.Purchased.sum()),'nonpurchased_sessions':int((fact.Purchased==0).sum()),'conversion_rate':float(fact.Purchased.mean()),'sensitivity_sessions':len(sensitivity),'sensitivity_purchases':int(sensitivity.Purchased.sum()),'sensitivity_conversion_rate':float(sensitivity.Purchased.mean()),'mean_product_pages':float(fact.ProductPages.mean()),'product_page_iqr_upper_fence':pf,'flagged_high_product_pages':int(fact.HighProductPageFlag.sum()),'product_duration_iqr_upper_fence':df,'flagged_high_product_duration':int(fact.HighProductDurationFlag.sum()),'zero_product_page_conversions_retained':int(fact.NoProductPagePurchaseFlag.sum()),'months_observed':sorted(fact.MonthNumber.unique().tolist()),'missing_months_in_released_sample':sorted(set(range(1,13))-set(fact.MonthNumber)),'month_normalization_rows':int(raw.Month.eq('June').sum()),'invalid_numeric_or_ratio_values':0,'foreign_key_violations':0}
(ROOT/'docs/quality_report.json').write_text(json.dumps(audit,indent=2)+'\n')
raw.describe(include='all').T.to_csv(ROOT/'docs/raw_profile.csv')
fact.describe(include='all').T.to_csv(ROOT/'docs/clean_profile.csv')
# Compact offline payload: one entry per source session; no user identifiers.
v={'Returning':0,'New':1,'Other':2}
rows=[[int(a),v[b],int(c=='Weekend'),int(t),int(p),int(pg),int(ba),int(r)] for a,b,c,t,p,pg,ba,r in zip(fact.MonthNumber,fact.VisitorSegment,fact.DayType,fact.TrafficCode,fact.Purchased,fact.ProductPages,fact.PageBandOrder,fact.RepeatVectorFlag)]
(ROOT/'index.html').write_text((ROOT/'src/dashboard.template.html').read_text().replace('@@DATA@@',json.dumps(rows,separators=(',',':'))))
print(json.dumps(audit,indent=2))
