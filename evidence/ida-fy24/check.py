import json,re
from collections import defaultdict
from datetime import date,datetime,timedelta
def dt(s): return datetime.strptime(s,'%d-%b-%Y').date() if s else None
def read(n): return json.load(open(n+'.json'))
for c in ('RW','UG'):
 j=read(c); assert len(j['projects'])==int(j['total'])
 for p,r in sorted(j['projects'].items()):
  d=r.get('boardapprovaldate','')[:10]
  if not ('2023-07-01'<=d<='2024-06-30'): continue
  if r.get('countrycode')!=[c] or r.get('lendinginstr')!='Investment Project Financing' or not int(r['idacommamt'].replace(',','')):continue
  x=read(p); a=x['data']; assert x['count']==len(a)<1000
  g=defaultdict(list)
  for q in a:
   assert q['project_id']==p
   g[q['credit_number']].append(q)
  print(p,d,r['idacommamt'],len(a))
  for id,rows in sorted(g.items()):
   rows.sort(key=lambda a:dt(a['end_of_period']))
   days=[dt(v['end_of_period']) for v in rows]; assert len(days)==len(set(days))
   assert all(v['board_approval_date']==rows[0]['board_approval_date'] for v in rows)
   key='disbursed_amount_us_'
   first=next((i for i,v in enumerate(rows) if v[key]>0),None)
   if first is None:
    h=rows[-1]
    print(id,'never +',h['credit_status'], h['effective_date_most_recent'],days[-1]);continue
   h=rows[first]; hi=dt(h['last_disbursement_date']); mo=days[first].replace(day=1); eff=dt(h['effective_date_most_recent']); lo=days[first-1]+timedelta(days=1) if first else None
   assert dt(h["board_approval_date"]).isoformat()==d
   if not (lo and hi and rows[first-1][key]==0 and lo==mo and lo<=hi<=days[first]):
    print(id,"DATE CONFLICT; only first positive reporting month",days[first], "prior bound",lo,"latest field",hi,"amount",h[key]); continue
   print(id,h['board_approval_date'],eff,lo,hi,h[key], (lo-eff).days if lo and eff else None,(hi-eff).days if eff else None, 'gapdays', (hi-lo).days if lo else None)
