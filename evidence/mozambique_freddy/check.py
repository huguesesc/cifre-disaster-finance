import csv
from datetime import date
from pathlib import Path
w=Path(__file__).parent
rows=list(csv.DictReader((w/'observations.csv').open()))
ops={'P172350','P175266','P173518','P176459'}
assert {r['project'] for r in rows if r['stage']=='allocation'} == ops
assert sum(int(r['cash_usd']) for r in rows if r['stage']=='allocation') == 150_000_000
alloc={r['project']:int(r['cash_usd']) for r in rows if r['stage']=='allocation'}
fy24={r['project']:int(r['cash_usd']) for r in rows if r['stage']=='cerc_expenses' and r['period_start']=='2024-01-01'}
assert set(fy24)==ops-{'P173518'}
assert 29_797_922-27_971_892==1_826_030
assert 47_651_157-27_971_892-19_679_266 == -1
assert 50_000_000-12_884-43_099_800-6_887_317 == -1
assert 764_132+15_675_386+3_011_448 == 19_450_966
assert 3_284_023 - 3_011_448 == 272_575
assert all(not r['cash_usd'] for r in rows if r['stage']=='contract_signed_actual')
assert len({(r['project'],r['stage'],r['period_start']) for r in rows})==len(rows)
for r in rows:
 assert (w/r['source']).is_file()
 assert date.fromisoformat(r['period_start'])<=date.fromisoformat(r['period_end'])
 print(r['project'],r['stage'],r['period_start'],r['cash_usd'] or 'not recorded')
print('Comparable budget scope, excluding unknown D9410:',sum(alloc[k] for k in fy24))
print('Sum of 3 FY24 project-booked expense totals (not four-project or beneficiary spending):',sum(fy24.values()))
for r in rows:
 if r['stage'] in {'contract_signed_actual','borrower_agency_receipt'}:
  print('days after May 3 authorization:',r['project'],r['period_start'],(date.fromisoformat(r['period_start'])-date(2023,5,3)).days)
