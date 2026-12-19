import pandas as pd
K=['#REF_BACEN','NU_ORDEM']
def pull(name,cols,f):
 out=[]
 for x in pd.read_csv(name+'.gz',sep=';',usecols=K+cols,dtype='string',chunksize=240000):
  y=f(x)
  if len(y): out.append(y)
 return pd.concat(out,ignore_index=True)
def iy(name):
 return pd.concat([pull(name+'_'+y,OP if name.endswith('ESTADO') else BAL,readop if name.endswith('ESTADO') else readbal) for y in ['2023','2024']],ignore_index=True)
def dt(x,key): return pd.to_datetime(x[key],format='%d/%m/%Y',errors='coerce')
OP=['CD_ESTADO','DT_EMISSAO','DT_VENCIMENTO','CD_TIPO_SEGURO','CNPJ_IF']
BAL=['ANO_BASE','MES_BASE','VL_ULTIMO_DIA','CD_SITUACAO_OPERACAO','IB_RENEGOCIADA']
def readop(x): return x.loc[(x.CD_ESTADO=='RS') & dt(x,'DT_EMISSAO').le('2024-03-31') & x.CD_TIPO_SEGURO.isin(['1','2'])]
def readbal(x):
 x=x.loc[x.ANO_BASE.eq('2024') & x.MES_BASE.isin(['3','4','5','6','7','8','9','10','11','12'])]
 return x.loc[x[K[0]].isin(rkey) & pd.MultiIndex.from_frame(x[K]).isin(keyop)]
op=iy('SICOR_OPERACAO_BASICA_ESTADO')
print('ops',len(op),op.duplicated(K).sum(),op.CD_TIPO_SEGURO.value_counts().to_dict(),flush=True)
keyop=pd.MultiIndex.from_frame(op[K].drop_duplicates())
base=op[K].drop_duplicates(); keybase=pd.MultiIndex.from_frame(base)
def sel(x): return pd.MultiIndex.from_frame(x[K]).isin(keybase)
def copsel(x): return x.loc[sel(x) & dt(x,'DT_COMUNICACAO').between('2024-04-30','2024-06-30') & x.CD_EVENTO.isin(['17','127'])]
cop=pull('SICOR_COP_BASICO',['DT_COMUNICACAO','CD_STATUS','CD_EVENTO'],copsel)
print('notices',len(cop),cop.duplicated(K).sum(),cop.CD_EVENTO.value_counts().to_dict(),cop.CD_STATUS.value_counts(dropna=False).to_dict(),flush=True)
c=cop.assign(notice=dt(cop,'DT_COMUNICACAO')).groupby(K).notice.min(); keycop=c.index
def sub(x): return x.loc[pd.MultiIndex.from_frame(x[K]).isin(keycop)]
j=pull('SICOR_SUMULA_JULGAMENTO',['CD_DECISAO','DT_DECISAO','CD_INSTANCIA','CD_STATUS','DT_BASE'],sub)
p=pull('SICOR_PARCELAS_PROAGRO',['DT_PAGAMENTO','CD_STATUS','CD_NATUREZA_PARCELA','VL_PAGO','DT_BASE'],sub)
j=j.join(c,on=K);j['date']=dt(j,'DT_DECISAO')
p=p.join(c,on=K);p['date']=dt(p,'DT_PAGAMENTO');p['amt']=pd.to_numeric(p.VL_PAGO,errors='coerce')
print('judgements all',len(j),j.duplicated(K).sum(),j.CD_DECISAO.value_counts(dropna=False).to_dict(),j.CD_STATUS.value_counts(dropna=False).to_dict(),pd.crosstab(j.CD_INSTANCIA,j.CD_DECISAO).to_dict(),flush=True)
jf=j.loc[j.date.ge(j.notice)]
print('judgements after',len(jf),len(jf.drop_duplicates(K)),jf.CD_DECISAO.value_counts(dropna=False).to_dict(),flush=True)
pf=p.loc[p.date.ge(p.notice)&p.amt.gt(0)]
print('positive installments after any parcel',len(pf),len(pf.drop_duplicates(K)),pf.CD_NATUREZA_PARCELA.value_counts(dropna=False).to_dict(),pd.crosstab(pf.CD_NATUREZA_PARCELA,pf.CD_STATUS).to_dict(),flush=True)
f=jf.groupby(K).date.min().rename('decision')
pp=pf.loc[pf.CD_STATUS.eq('6')&pf.CD_NATUREZA_PARCELA.isin(['110','111','112','114','115','116','164','165'])]
g=pp.groupby(K).date.min().rename('paid'); h=(g-f).dt.days
print('qual payments',len(pp),len(g),'timed vs decision',h.notna().sum(),'negative',h.lt(0).sum(),'quantiles nonnegative',h[h.ge(0)].quantile([.1,.25,.5,.75,.9]).to_dict(),flush=True)
print('notice to first decision days',(f-c).dt.days.dropna().quantile([.1,.25,.5,.75,.9]).to_dict(),flush=True)
for label,frame in [('cohort',op.merge(base,on=K)),('notice',cop),('judgement',j),('installment',p)]: frame.to_csv(label+'-rs-issuance.csv.gz',index=False)
