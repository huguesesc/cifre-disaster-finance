#!/usr/bin/env python3
"""Offline verifier (stdlib only, no network) for contract_execution_27.csv.

Unit: PRISE 2024 Tabela 60 header says (1,000 MT) => MZN = printed value x 1000.
Descriptive only; no causal claims. Exit 0 iff every check passes.
"""
import csv, re, statistics
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

H = Path(__file__).resolve().parent
EXPECT = "wb_contract_number,borrower_ref,scope_tier,province_or_municipality,contractor,signing_date,days_since_ane_receipt,step_usd,prise2024_page,prise2024_road_label,prise2024_budget_mzn,prise2024_executed_mzn,prise2024_exec_pct,physical_target,physical_achieved,completion_status,match_basis,limitation".split(",")
fails = []
def ck(ok, msg):
    if not ok: fails.append(msg)
rd = lambda n: list(csv.DictReader((H / n).open(encoding="utf-8")))
rdr = csv.reader((H / "contract_execution_27.csv").open(encoding="utf-8"))
ck(next(rdr) == EXPECT, "header mismatch")
mc, ex, pr = rd("matched_contracts.csv"), rd("contract_execution_27.csv"), rd("prise_2024_cerc_extract.csv")
txt = (H / "prise_2024_cerc_extract.txt").read_text(encoding="utf-8")
M = lambda s: D(s) if s != "" else None

# ---- 1. identity vs matched_contracts.csv
ck(len(mc) == 27 and len(ex) == 27, "row count != 27")
ck([r["wb_contract_number"] for r in mc] == [r["wb_contract_number"] for r in ex], "contract ids/order differ")
for a, b in zip(mc, ex):
    ck(a["borrower_contract_reference_number"] == b["borrower_ref"], f"{b['wb_contract_number']} borrower_ref")
    ck(a["contract_signing_date"] == b["signing_date"], f"{b['wb_contract_number']} signing_date")
    ck(a["days_since_ane_receipt"] == b["days_since_ane_receipt"], f"{b['wb_contract_number']} days")
    ck(D(a["contract_amount_usd"]) == D(b["step_usd"]), f"{b['wb_contract_number']} step_usd")
    ck(a["scope_type"] == b["scope_tier"], f"{b['wb_contract_number']} scope_tier")
    ck(a["suppliers"] == b["contractor"], f"{b['wb_contract_number']} contractor")
tiers = Counter(r["scope_tier"] for r in ex)
ck(tiers == {"provincial_road_works": 21, "municipal_cerc_works": 6}, f"tiers {tiers}")
ck(min(r["signing_date"] for r in ex) == "2023-11-24" and ex[0]["days_since_ane_receipt"] == "157", "earliest 157d")

# ---- 2. extract integrity (unit + sums)
ck("(1,000 MT)" in txt and "Tabela 60" in txt, "unit header not found in txt")
for m in re.findall(r"^=== PAGE (\d+) ===$", txt, re.M): pass
ck(set(re.findall(r"^=== PAGE (\d+) ===$", txt, re.M)) == {"26","27","28","77","78","79","80"}, "page markers")
for r in pr: ck(int(r["pdf_page"]) - int(r["printed_page"]) == 2, "page offset")
tol = D("20")  # MZN; PDF prints thousands to 2 dp and sums to the cent only up to rounding
groups = {}
for r in pr:
    if r["row_type"] == "group_budget" and r["province_or_municipality"] != "Supervision":
        groups[r["budget_group"]] = r
    ck(r["budget_mzn"] == "" or D(r["budget_mzn"]) == D(r["budget_kmt"]) * 1000, "mzn conversion")
summ = {r["province_or_municipality"]: r for r in pr if r["row_type"] == "summary"}
roads = {}
for r in pr:
    if r["row_type"] == "road": roads.setdefault(r["budget_group"], []).append(r)
prov_names = ["Gaza","Inhambane","Sofala","Manica","Tete","Zambezia","Niassa"]
muni_names = ["Quelimane","Matola","Alto Molocue","Quissico","Lichinga","Milange"]
for n in prov_names + muni_names:
    gs = [g for g in groups.values() if g["province_or_municipality"] == n]
    for f in ("budget_mzn", "expense_mzn"):
        ck(abs(sum(M(g[f]) or 0 for g in gs) - D(summ[n][f])) <= tol, f"{n} {f} cells != summary")
nat = [r for r in pr if r["row_type"] == "summary" and r["province_or_municipality"] == ""]
nat_prov, sup, tot = nat[0], nat[1], nat[2]
sup_cells = [r for r in pr if r["province_or_municipality"] == "Supervision"]
for f in ("budget_mzn", "expense_mzn"):
    ck(abs(sum(D(summ[n][f]) for n in prov_names) - D(nat_prov[f])) <= tol, f"national provincial {f}")
    ck(abs(sum(M(r[f]) or 0 for r in sup_cells) - D(sup[f])) <= tol, f"supervision {f}")
    ck(abs(sum(M(g[f]) or 0 for g in groups.values()) + D(sup[f]) - D(tot[f])) <= tol * 2, f"grand total {f}")
# unit check against the Gaza 3-road package (MZN 191.17m; MZN ~192m in press item)
g1 = D(groups["G1"]["expense_mzn"])
ck(g1 == D("191168840.00") and round(g1 / D(10**6), 2) == D("191.17"), "Gaza package != MZN 191.17m")
ck(D(groups["G1"]["budget_mzn"]) == g1, "Gaza budget==expense")
ck("excepção de nove (9) obras" in re.sub(r"\s+", " ", txt).replace("ex- cepção", "excepção"), "p.28 narrative sentence")

# ---- 3. per-contract arithmetic
used = {}
tot_b = tot_e = D(0); tot_usd_m = D(0)
for r in ex:
    wb = r["wb_contract_number"]
    if r["completion_status"].startswith("unmatched"):
        ck(r["match_basis"] == "unmatched" and all(r[k] == "" for k in ("prise2024_budget_mzn","prise2024_executed_mzn","prise2024_exec_pct","prise2024_page","physical_target","physical_achieved")), f"{wb} unmatched must be blank")
        continue
    gids = re.findall(r"(?:^| \| )([A-Z]+\d+)\[", r["prise2024_road_label"])
    ck(gids != [], f"{wb} no group ids")
    b = e = D(0); anyb = False; pages = set()
    for g in gids:
        ck(g not in used, f"{g} used twice ({used.get(g)} and {wb}) -> double count"); used[g] = wb
        row = groups[g]; pages.add(row["printed_page"])
        if row["budget_mzn"] != "": b += D(row["budget_mzn"]); e += D(row["expense_mzn"] or 0); anyb = True
        labels = "; ".join(x["label"] for x in roads[g])
        ck(f"{g}[{labels}]" in r["prise2024_road_label"], f"{wb} road labels differ from extract")
    ck(";".join(sorted(pages)) == r["prise2024_page"], f"{wb} page")
    if not anyb:
        ck(r["prise2024_budget_mzn"] == "" and r["prise2024_executed_mzn"] == "" and r["prise2024_exec_pct"] == "", f"{wb} blank budget expected")
    else:
        ck(D(r["prise2024_budget_mzn"]) == b and D(r["prise2024_executed_mzn"]) == e, f"{wb} MZN sums")
        if b != 0:
            ck(D(r["prise2024_exec_pct"]) == (e / b * 100).quantize(D("0.01")), f"{wb} exec_pct")
            printed = D(groups[gids[0]]["execution_pct"]) if len(gids) == 1 else None
            if printed is not None: ck(abs(printed - D(r["prise2024_exec_pct"])) <= D("0.5"), f"{wb} pct vs printed")
        else: ck(r["prise2024_exec_pct"] == "", f"{wb} 0/0 pct must be blank")
        tot_b += b; tot_e += e
    rr = [x for g in gids for x in roads[g]]
    fk = sum(D(x["flat_km"]) for x in rr if x["flat_km"] != ""); dk = sum(D(x["done_km"]) for x in rr if x["done_km"] != "")
    if any(x["flat_km"] != "" for x in rr):
        ck(r["physical_target"] == f"{fk} km" and r["physical_achieved"] == f"{dk} km", f"{wb} physical km")
    else:
        du = sum(D(x["done_un"]) for x in rr if x["done_un"] != "")
        ck(r["physical_target"] == "" and (r["physical_achieved"] in ("", f"{du} Un")), f"{wb} physical Un")
    ck(r["completion_status"] in ("completed_100pct_per_table60","partial_per_table60","not_executed_per_table60"), f"{wb} status")
    ck(r["match_basis"] != "unmatched" and r["limitation"] != "", f"{wb} basis/limitation")
# non-double-counted totals == distinct group sums
ck(tot_b == sum(D(groups[g]["budget_mzn"] or 0) for g in used), "total budget != distinct groups")
ck(len(used) == len({g for g in used}), "dup groups")
step_total = sum(D(r["step_usd"]) for r in ex)
ck(step_total == D("53154295.33"), f"STEP total {step_total}")
# coverage of the PRISE provincial budget by the 21 provincial contracts
prov_b = sum(D(r["prise2024_budget_mzn"]) for r in ex if r["scope_tier"] == "provincial_road_works" and r["prise2024_budget_mzn"] != "")
ck(abs(prov_b - D(nat_prov["budget_mzn"])) <= tol, "provincial contracts do not cover national provincial budget")

# ---- 4. report
mt = [r for r in ex if not r["completion_status"].startswith("unmatched")]
def cov(name, rows):
    m = [r for r in rows if not r["completion_status"].startswith("unmatched")]
    print(f"  {name}: matched {len(m)}/{len(rows)}, unmatched {len(rows)-len(m)}")
print("== Coverage (contracts matched to a PRISE 2024 CERC row)")
cov("all", ex); cov("provincial", [r for r in ex if r["scope_tier"]=="provincial_road_works"]); cov("municipal", [r for r in ex if r["scope_tier"]=="municipal_cerc_works"])
print("  match basis strength:", dict(Counter(r["match_basis"].split(":")[0].split(";")[0] for r in mt)))
usd_m = sum(D(r["step_usd"]) for r in mt)
print(f"== Money (PRISE unit 1,000 MT x 1000 = MZN; each merged cell counted once)")
print(f"  PRISE budget MZN {tot_b:,.2f} | executed MZN {tot_e:,.2f} | pct {tot_e/tot_b*100:.2f}%")
print(f"  STEP USD matched {usd_m:,.2f} | overall {step_total:,.2f}")
print(f"  implied MZN budget per STEP USD (matched with budget): {tot_b/sum(D(r['step_usd']) for r in mt if r['prise2024_budget_mzn'] not in ('','0.00')):.2f}")
for t in ("provincial_road_works", "municipal_cerc_works"):
    rs = [r for r in ex if r["scope_tier"] == t and r["prise2024_budget_mzn"] != ""]
    print(f"  {t}: budget {sum(D(r['prise2024_budget_mzn']) for r in rs):,.2f} executed {sum(D(r['prise2024_executed_mzn']) for r in rs):,.2f}")
print(f"  PRISE CERC total budget {D(tot['budget_mzn']):,.2f}; Quelimane (no STEP-27 contract) {D(summ['Quelimane']['budget_mzn']):,.2f}; supervision {D(sup['budget_mzn']):,.2f}")
print("== Signing lag, days since ANE receipt (min/p25/median/p75/max)")
def dist(name, rows):
    v = sorted(int(r["days_since_ane_receipt"]) for r in rows)
    q = statistics.quantiles(v, n=4, method="inclusive")
    print(f"  {name} (n={len(v)}): {v[0]}/{q[0]:g}/{q[1]:g}/{q[2]:g}/{v[-1]}")
dist("all", ex); dist("provincial", [r for r in ex if r["scope_tier"]=="provincial_road_works"]); dist("municipal", [r for r in ex if r["scope_tier"]=="municipal_cerc_works"])
print("== Physical completion per Tabela 60 realization column (27 contracts)")
print("  ", dict(Counter(r["completion_status"] for r in ex)))
for t in ("provincial_road_works", "municipal_cerc_works"):
    print(f"   {t}:", dict(Counter(r["completion_status"] for r in ex if r["scope_tier"] == t)))
# ---- 5. cross-check with World Bank documents (text files in bundle)
am = re.sub(r"\s+", " ", (H / "sources" / "p176459_am_2024-11-25.txt").read_text(encoding="utf-8"))
ck("out of 21 roadworks contracts, 9 have been completed (42.8%)" in am and "out of 8 contracts, 5 have been completed (62.5%)" in am, "Aide Memoire CERC counts")
ck("overall physical progress of 92% and financial progress of 78%" in am, "AM progress")
isr26 = (H / "sources" / "p176459_isr_2026-06-24.txt").read_text(encoding="utf-8")
isr25 = (H.parent / "mozambique_freddy" / "padim-isr-jun25.txt").read_text(encoding="utf-8")
ck("2,999" in isr26 and "31-Mar-2026" in isr26 and "20-Jun-2025" in isr25 and "2,999" in isr25, "ISR km indicator")
prov_rows = [r for r in ex if r["scope_tier"] == "provincial_road_works"]
muni_rows = [r for r in ex if r["scope_tier"] == "municipal_cerc_works"]
ck(len(prov_rows) == 21, "STEP provincial count != AM 21")
c100 = lambda rs: sum(r["completion_status"] == "completed_100pct_per_table60" for r in rs)
print("== Cross-check with World Bank P176459 documents")
print(f"  Aide Memoire 2024-11-25: provincial 21 contracts / 9 completed; municipal 8 contracts / 5 completed; physical 92%, financial 78%")
print(f"  STEP-27 provincial = {len(prov_rows)} (equals AM 21); STEP-27 municipal = {len(muni_rows)} (AM says 8; the 27 contain 6)")
print(f"  PRISE 2024 (FY end): provincial contracts with all rows 100% = {c100(prov_rows)}/21 (AM Nov-2024: 9/21); municipal = {c100(muni_rows)}/6 (AM: 5/8)")
print(f"  PRISE p.26/28: ANE reports CERC works all complete except 9 provincial works (Inhambane, Tete, Zambezia, Niassa) + 2 in Quelimane; TOTAL done {tot['done_km']} km of {tot['flat_km']} km")
print("  ISR 2025-06-20 and 2026-06-24 (archived): CERC road indicator 2,999 km (closing target 1,700); PRISE 2024 total done = 2,517 km. Definitions differ; shown side by side only.")
print("  Aide Memoire, PRISE and ISR use different dates/definitions of 'completed'; no reconciliation is claimed.")
if fails:
    print("\nFAIL:"); [print(" -", f) for f in fails]; raise SystemExit(1)
print("\nOK: all execution-27 checks passed")
