import pandas as pd, numpy as np
K=['#REF_BACEN','NU_ORDEM']
def get(f,sep=','): return pd.read_csv(f+'.csv.gz' if sep==',' else f+'.gz',sep=sep,dtype={K[0]:str,K[1]:str})
def mi(d): return pd.MultiIndex.from_frame(d[K])
def q(x): return x.dropna().quantile([.1,.25,.5,.75,.9]).to_dict()
op=get('cohort-rs-issuance')
bal=pd.concat([get('matched_'+y,';') for y in ['2024']],ignore_index=True)
print('eligible issued pooled',len(op),'balance records',len(bal),'duplicate rows for key month',bal.duplicated(K+['MES_BASE']).sum())
assert not bal.duplicated(K+['MES_BASE']).any()
mar=bal[(bal.MES_BASE==3)&bal.VL_ULTIMO_DIA.gt(0)]
B=mi(mar)
cop=get('notice-rs-issuance');cop=cop.loc[mi(cop).isin(B)]
J=get('judgement-rs-issuance'); J=J.loc[mi(J).isin(B)].copy()
P=get('installment-rs-issuance'); P=P.loc[mi(P).isin(B)].copy()
J[['notice','date']]=J[['notice','date']].apply(pd.to_datetime)
P[['notice','date']]=P[['notice','date']].apply(pd.to_datetime)
J=J.loc[J.date.ge(J.notice)]
P=P.loc[P.date.ge(P.notice) & P.amt.gt(0) & P.CD_STATUS.eq(6) & P.CD_NATUREZA_PARCELA.isin([110,111,112,114,115,116,164,165])]
print('frozen',len(B),'banks',op.loc[mi(op).isin(B)].CNPJ_IF.nunique(),'notices',len(cop),cop.duplicated(K).sum(),cop.CD_STATUS.value_counts().to_dict(),cop.CD_EVENTO.value_counts().to_dict(),'judgment after',len(J),'any coverage payment',len(P.drop_duplicates(K)))
print('notice-recorded decision',q((J.date-J.notice).dt.days))
g=P.groupby(K).date.min()
tab=J.join(g.rename('paid'),on=K)
tab['gap']=(tab.paid-tab.date).dt.days
print('joint',tab.gap.notna().sum(),'negative',tab.gap.lt(0).sum(),'neg by inst',tab[tab.gap.lt(0)].CD_INSTANCIA.value_counts().to_dict())
for a in [5,6,7]:
 t=tab[tab.CD_INSTANCIA.eq(a)]
 print('instance',a,len(t),q((t.date-t.notice).dt.days),t.gap.notna().sum(),t.gap.lt(0).sum(),q(t.gap[t.gap.ge(0)]))
k_notice=mi(cop.drop_duplicates(K))
bal=bal.loc[mi(bal).isin(B)]
for m in [3,4,5,6,7,8,9,12]:
 x=bal.loc[bal.MES_BASE.eq(m)]
 y=x.loc[mi(x).isin(k_notice)]
 print(m,'all',len(x),x.CD_SITUACAO_OPERACAO.value_counts().sort_index().to_dict(),'claims',len(y),y.CD_SITUACAO_OPERACAO.value_counts().sort_index().to_dict())
