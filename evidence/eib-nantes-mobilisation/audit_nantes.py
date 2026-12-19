"""Reproduce the Nantes borrower-ledger event join. Requires pdftotext."""
from pathlib import Path
from datetime import date
import csv, subprocess, re
from collections import Counter
ROOT=Path(__file__).parent
SIGN="17/11/2023"
def page(file,p):
    return subprocess.check_output(['pdftotext','-layout','-f',str(p),'-l',str(p),str(ROOT/'sources'/file),'-'],text=True)
def extract(file,p,scope):
    out=[]
    for line in page(file,p).splitlines():
        if 'BEI Banque' not in line or SIGN not in line:
            continue
        m=re.search(r'(\S+)\s+BEI Banque.*?17/11/2023\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}/\d{2}/\d{4})\s+([0-9 ]+,\d\d)\s+(\S+)',line)
        assert m,line
        i,d,r,n,t=m.groups()
        amount=int(n.split(',')[0].replace(' ',''))
        out.append((scope,i,d,amount,t,r))
    return out
fy24=extract('nantes_ca_principal_2024.pdf',171,'principal')+extract('nantes_ca_annexes_2024.pdf',286,'transport')
fy25=extract('nantes_cfu_principal_2025.pdf',115,'principal')+extract('nantes_cfu_annexes_2025.pdf',396,'transport')
assert set(fy24)<=set(fy25)
assert len(fy24)==3 and len(fy25)==5
known_annual=Counter()
for scope,i,d,n,t,r in fy25:
    known_annual[d[:4]]+=n
assert known_annual=={'2024':70_000_000,'2025':70_000_000}
assert sum(n for scope,i,d,n,t,r in fy24)==70_000_000
assert len({d for _,_,d,_,_,_ in fy25})==3
assert len({(d,n) for _,_,d,n,_,_ in fy25})==4
assert 'date de la première mobilisation' in page('nantes_cfu_annexes_2025.pdf',398)
assert re.search(r'premiers tirages.*?70\s*M€',page('nantes_financial_report_2024.pdf',9),re.S)
assert re.search(r'deux tirages.*?70\s*M€',page('nantes_financial_report_2025.pdf',10),re.S)
signature=date(2023,11,17); ceremony=date(2024,2,9)
with (ROOT/'verified_mobilisation_rows.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['eib_project','fiscal_scope','ledger_line','event_stage','reported_date','nominal_eur','rate_type','first_repayment_as_reported','days_from_signature'])
    for scope,i,d,n,t,r in sorted(fy25,key=lambda x:(x[2],x[0],x[1])):
        days=(date.fromisoformat(d)-signature).days
        w.writerow(['20220414',scope,i,'BORROWER_RECORDED_MOBILISATION',d,n,t,r,days])
first=date.fromisoformat(min(row[2] for row in fy25))
assert (first-signature).days==151
assert (first-ceremony).days==67
print(f'5 ledger lines, 3 dates, FY24 €{known_annual["2024"]:,}, FY25 €{known_annual["2025"]:,}, cumulative €{sum(known_annual.values()):,}')
print(f'First recorded mobilisation {first}, 151 days after contract signature; using reported ceremony would yield 67 days (84-day error).')
print('Deduplicating only on date and amount would remove one distinct €35m line.')
