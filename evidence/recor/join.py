import csv, json
from datetime import date, datetime
from collections import defaultdict
def read(path):
    j=json.load(open(path))
    assert len(j["data"])==j["count"] and {r["project_id"] for r in j["data"]}=={"P504023"}
    return j["data"]
def dt(t):
    return datetime.strptime(t,"%d-%b-%Y").date()
planned = date(2024,8,18)
direct=(431877,431882,431889,431897,431902,431908,431912,431915,431917,431923)
cancelled=(460194,460237,460249)
s=defaultdict(list)
for r in read("step.json"):
    s[r["borrower_contract_reference_number"]].append(r)
record=next(r for r in sorted(read("ida.json"),key=lambda r:dt(r["end_of_period"])) if r["disbursed_amount_us_"]>0)
a=dt(record["last_disbursement_date"])
with open("fixed_plan_to_step.csv","w",newline="") as f:
    w=csv.writer(f);w.writerow(["reference","cohort","baseline_planned_signing","step_signed","days_after_baseline_target","days_after_first_positive_month_last_disbursement_field","amount_committed_usd","wb_contract_number","link_status"])
    for i in direct+cancelled:
        included=i in direct
        ref=f"RW-RTDA-{i}-CW-{'DIR' if included else 'RFB'}"
        rs=s.get(ref,[])
        assert len(rs)<=1,ref
        cohort="direct_selection" if included else "cancelled_apr_2025"
        if rs:
            r=rs[0];d=dt(r["contract_signing_date"])
            w.writerow([ref,cohort,planned if included else "",d,(d-planned).days if included else "",(d-a).days,r["supplier_contract_amount_usd"],r["wb_contract_number"],"exact"])
        else:
            w.writerow([ref,cohort,planned if included else "","","","","","","unmatched"])
