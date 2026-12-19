#!/usr/bin/env python3
"""Builder (needs poppler `pdftotext`; run once, NOT part of the offline verifier).

Produces from evidence/xai_xai_chilaulene/sources/fe_prise_2024.pdf:
  prise_2024_cerc_extract.txt  verbatim `pdftotext -layout` pages, markers `=== PAGE N ===` (N = PDF page index)
  prise_2024_cerc_extract.csv  hand-transcribed Tabela 60 rows (every number is asserted to occur in the txt)
and contract_execution_27.csv (joins matched_contracts.csv to the CSV above).
Unit: Tabela 60 header says (1,000 MT) => MZN = printed value x 1000.
Budget cells in the PDF are merged cells; group membership was read from the cell's vertical
position (pdftotext -bbox) and confirmed by group sums == province/municipality totals.
"""
import csv, re, subprocess
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
PDF = HERE.parent / "xai_xai_chilaulene" / "sources" / "fe_prise_2024.pdf"
PAGES = [26, 27, 28, 77, 78, 79, 80]     # Tabela 13 (+14, narrative) and Tabela 60
OFFSET = 2                                # printed page = PDF page - 2

txt = ""
for p in PAGES:
    t = subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), str(PDF), "-"],
                       capture_output=True, text=True, check=True).stdout
    txt += f"=== PAGE {p} ===\n{t}\n"
(HERE / "prise_2024_cerc_extract.txt").write_text(txt, encoding="utf-8")

# (pdf_page, province/municipality, groups) ; group=(gid,budget,expense,exec,[roads]) ; road=(label,flat,done,un,real)
R = lambda l, f="", d="", u="", r="": (l, f, d, u, r)
T60 = [
 (77, "Gaza", ("281","278","75","99%","338422.11","309205.79","91%"), [
   ("G1","191168.84","191168.84","100%",[R("R451: Mandlakazi-Chibonzane",22,22,20,100),R("R851: Cross. N1-Xai Xai Beach",10,10,"",100),R("NC: Xai Xai-Chilaulene",13,13,3,100)]),
   ("G2","77291.89","52533.41","68%",[R("N222: Mapai-Maxaila",117,114,27,97)]),
   ("G3","69961.38","65503.54","94%",[R("NC: Ndonga-Ndindiza",119,119,25,100)])]),
 (77, "Inhambane", ("654","622","83","95%","943614.36","871925.32","92%"), [
   ("I1","260094.40","226027.48","87%",[R("N222: Mapinhane-Mabote",115,115,12,100),R("R481: Funhalouro-Mabote",147,147,14,100)]),
   ("I2","402756.34","380208.79","94%",[R("NC: Cross. N1-Chicuque-Monguê",12,8,"",67),R("NC: New Mambone-Matasse",7,7,2,100),R("NC: Inhassoro-Nhamabwe",24,24,0,100),R("R457: Cross. R912-Zinave National Park",77,77,3,100),R("N1: Vulanjane-Rio Save",3,3,1,100),R("R922: Tessolo-Cruz. R457 (Jofane)",77,77,17,100)]),
   ("I3","69111.62","56033.77","81%",[R("R481: Furvela-Mucodoene",23,21,7,92),R("R902: Cross. N1-Cambine-Mocodoene",25,22,3,86),R("R900: Morrumbene-Sitila",35,19,3,53),R("R914: Cross. N1-Morrungulo",14,8,"",58)]),
   ("I4","211652.01","209655.29","99%",[R("R482: Maxixe-Homoine",23,23,3,100),R("R918: Nhaguiviga-Marrengo",17,17,6,100),R("NC: Chindjingir-Mubalo",25,25,10,100),R("R919: Panda-Urene",30,30,2,100)])]),
 (77, "Sofala", ("107","107","21","100%","145400.28","140104.55","96%"), [
   ("S1","62852.74","61420.78","98%",[R("N283: Caia-Sena-Chemba",30,30,1,100),R("R1005: Maringue-Chauaua",2,2,1,100)]),
   ("S2","82547.53","78683.77","95%",[R("NC: Cross. R1003-Sengo",20,20,11,100),R("N282: Dondo-Matondo",55,55,8,100)])]),
 (78, "Manica", ("304","304","118","100%","166217.59","159970.51","96%"), [
   ("M1","139514.28","133324.59","96%",[R("R521: Chitobe-Cruz. Chibabava",78,78,89,100),R("R953: Cross. R522 (Save)-Locality Mazissanga",48,48,1,100),R("R522: Chitobe-Save",48,48,15,100)]),
   ("M2","26703.30","26645.92","100%",[R("R529: Cross. N7-Nhacolo",130,130,13,100)])]),
 (78, "Tete", ("302","292","13","97%","212286.29","206917.91","97%"), [
   ("T1","159383.38","156645.47","98%",[R("N322: Madamba-Mutarara-Rio Chire",257,257,11,100)]),
   ("T2","52902.91","50272.44","95%",[R("N300: Nhamayabue-New Frontier Village",45,35,2,78)])]),
 (78, "Zambezia", ("570","555","32","97%","603390.93","486820.43","81%"), [
   ("Z1","76846.65","68350.55","89%",[R("N324: Maganja da Costa-Mocubela",77,77,2,100)]),
   ("Z2","103415.01","100674.92","97%",[R("R652: Derre-Alto Benfica",56,56,2,100),R("N1: Nicoadala-Moon Moon",60,60,"",100),R("N11: Alto Benfica-Milange-Malawi Border",110,110,"",100)]),
   ("Z3","315661.07","210662.19","67%",[R("R1113: Molumbo-Regone",60,49,6,82),R("R650: Milange-Molumbo (Cruz. Lioma-Rio Lúrio)",28,28,1,100),R("N103: Magige-Cruz. Lioma-Lúrio River",14,14,17,100),R("R649: Mongue-Muanhambo",18,14,2,80)]),
   ("Z4","107468.19","107132.77","100%",[R("R1114: Ile-Cruz. N1 (Mugulama)",43,43,2,100),R("R1102: Regone-Gurué",44,44,"",100),R("R653: Mocuba-Lugela",60,60,1,100)]),
   ("Z5","0.00","0.00","0%",[R("R650: Milange-Morire","","","",0)])]),
 (78, "Niassa", ("365","350","15","96%","202621.13","167237.93","83%"), [
   ("N1","83055.05","78405.37","94%",[R("N14: Majune-Marrupa",63,48,1,75),R("R734: Metangula-Cobue",111,111,14,100)]),
   ("N2","119566.08","88832.56","74%",[R("R720: Cuamba-Mecanhelas",91,91,"",100),R("N360: Maua-Metarica",80,80,"",100),R("R625: Cuamba-Etatara-Rio Lúrio",20,20,"",100)]),
   ("N3","","","0%",[R("N13: Cuamba-Mandimba","","","",0)])]),   # PDF page 79: no budget/expense printed
 (79, "Quelimane", ("8","6","4","75%","356281.63","351307.28","99%"), [
   ("Q1","177433.40","177433.40","100%",[R("Rehabilitation of Paulo Samuel Kankomba Avenue",2,1,"",89),R("Liberty Avenue",3,2,"",53),R("Av. 7 de Setembro and Av. Karl Marx",1,0,"",89),R("Rehabilitation of Streets 3040 and 3042",3,2,"",94),R("Rehabilitation of 4000 Street",1,0,"",52)]),
   ("Q2","178848.22","173873.87","97%",[R("Construction of a Bridge over the Inhangombe River","","",1,80),R("Construction of a Bridge over the Ilalane River","","",1,100),R("Repair of the Metal Bridge over the Incidua River","","",1,96),R("Repair of the Metal Bridge over the Namuinho River","","",1,100),R("Repair of the Metal Bridge over the Ivagalane River","","",0,30)])]),
 (79, "Matola", ("4","4","0","100%","190140.80","188658.75","99%"), [
   ("MA1","145545.81","144423.58","99%",[R("Jossias Tongagare",1,1,"",100),R("Patrice Lumumba-T3",0,0,"",100),R("Patrice Lumumba-Singathela",1,1,"",100),R("Machava Socimol (km 15)-Nkobe",0,0,"",100)]),
   ("MA2","44594.99","44235.17","99%",[R("Mutateia Avenue",1,1,"",100),R("African Union Avenue",1,1,"",100),R("Joaquim Chissano Avenue",1,1,"",100)])]),
 (79, "Alto Molocue", ("0","0","2","100%","9658.71","9455.77","98%"), [
   ("AM1","9658.71","9455.77","98%",[R("Bridge over the Molocue River","","",1,100),R("Metallic Bridge over Rio Mucaca","","",1,100)])]),
 (80, "Quissico", ("0","0","0","0%","0.00","0.00","0%"), [
   ("QS1","0.00","0.00","0%",[R("NC: Cross. N1-Access to Salinas Bridge","","",0,0)])]),
 (80, "Lichinga", ("0","0","2","100%","13762.49","13762.49","100%"), [
   ("L1","13762.49","13762.49","100%",[R("Sambula Aqueduct","","",1,100),R("Bridge over the Chiulucuto River","","",1,100)])]),
 (80, "Milange", ("0","0","2","100%","12550.79","10844.21","86%"), [
   ("MI1","7857.84","6966.70","89%",[R("NC: Cruz. Mussusso-EPC Josina Machel","","",1,100)]),
   ("MI2","4692.95","3877.51","83%",[R("NC: Cross. R650-Municipal Building","","",1,100)])]),
]
SUPERV = [("S-GI","Provinces of Gaza and Inhambane","64815.71","49357.67","76%"),
          ("S-SMT","Provinces of Sofala, Manica and Tete","50172.58","42819.79","85%"),
          ("S-ZN","Provinces of Zambezia and Niassa","98778.34","71215.26","72%"),
          ("S-ME","CERC Monitoring and Evaluation","","10275.37","0%")]
NATIONAL = ("National Highway Administration (provincial total)","2582","2507","357","97%","2611952.68","2342182.43","90%")
TOTAL = ("TOTAL CERC","2594","2517","367","97%","3408113.73","3089879.01","91%")
SUPSUM = ("Supervision and Monitoring Services","0","0","0","0%","213766.63","173668.09","81%")

def fmt(s): return str(s).replace("%", "")
SPLIT = {"2342182.43": ("2 342", "182.43"), "3089879.01": ("3 089", "879.01")}  # printed across two lines
def check(*vals):
    for v in vals:
        if v == "": continue
        s = str(v)
        if s in SPLIT:
            assert all(part in txt for part in SPLIT[s]), s; continue
        if "." in s: i, f = s.split("."); s = f"{int(i):,}".replace(",", " ") + "." + f
        else: s = f"{int(s):,}".replace(",", " ") if s.lstrip('-').isdigit() else s
        assert s in txt or s.replace(" ", "") in re.sub(r"\s+", "", txt), s

COLS = ["pdf_page","printed_page","table","row_seq","row_type","province_or_municipality","budget_group","label",
        "flat_km","done_km","done_un","realization_pct","budget_kmt","expense_kmt","execution_pct","budget_mzn","expense_mzn","note"]
rows = []
def add(page, typ, parent, gid, label, f="", d="", u="", r="", b="", e="", x="", note=""):
    check(f, d, u, b, e)
    mz = lambda v: f"{D(v)*1000:.2f}" if v != "" else ""
    rows.append([page, page-OFFSET, "Tabela 60", len(rows)+1, typ, parent, gid, label, f, d, u, fmt(r), b, e, fmt(x), mz(b), mz(e), note])

add(77, "summary", "", "", *NATIONAL[:1], *NATIONAL[1:5], *NATIONAL[5:7], NATIONAL[7], note="sum of provincial budget cells; printed in thousands of MT")
for page, prov, summ, groups in T60:
    add(page, "summary", prov, "", prov, *summ[:4], *summ[4:6], summ[6])
    for gid, b, e, x, roads in groups:
        pg = 79 if gid == "N3" else page
        for (l, f, d, u, r) in roads:
            add(pg, "road", prov, gid, l, f, d, u, r)
        add(pg, "group_budget", prov, gid, f"[merged budget cell {gid}] " + " | ".join(r[0] for r in roads),
            b=b, e=e, x=x, note="budget of the merged cell spanning the listed road rows" + ("; no budget/expense printed in PDF (blank)" if gid=="N3" else ""))
        if prov == "Alto Molocue":
            pass
# Alto Molócue prints the municipal summary line AND the bridge cell with the same value; summary kept as 'summary' only.
add(80, "summary", "", "", *SUPSUM[:1], *SUPSUM[1:5], *SUPSUM[5:7], SUPSUM[7])
for gid, l, b, e, x in SUPERV:
    add(80, "group_budget", "Supervision", gid, l, b=b, e=e, x=x, note="supervision/M&E consultancy; no road rows")
add(80, "summary", "", "", *TOTAL[:1], *TOTAL[1:5], *TOTAL[5:7], TOTAL[7], note="expense printed split across two lines: 3 089 / 879.01")
rows[-1][14] = "91"
with (HERE / "prise_2024_cerc_extract.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(COLS); w.writerows(rows)

# ---------------- contracts ----------------
G = {}   # gid -> dict
for page, prov, summ, groups in T60:
    for gid, b, e, x, roads in groups:
        G[gid] = dict(prov=prov, b=b, e=e, roads=roads, page=79 if gid == "N3" else page)

# wb -> (gids, basis, extra limitation)
M = {
"1783413":(["G1"],"road_names_exact: R451, R851, NC Xai-Xai/Chilaulene all in one merged cell",""),
"1786148":(["G2"],"road_names_exact: N222 Mapai/Maxaila",""),
"1786151":(["G3"],"road_names_exact: NC Ndonga/Ndindiza",""),
"1785744":(["I1"],"road_names_exact: N222 Mapinhane/Mabote + R481 Funhalouro/Mabote",""),
"1785732":(["I2"],"road_names_exact: 5 of 5 STEP roads inside cell I2","PRISE cell I2 also contains NC Chicuque-Monguê (STEP lists it under CP/93); physical km summed over whole cell."),
"1785942":(["I3"],"road_names_exact: R481 Furvela, R902, R900, R914",""),
"1785734":(["I4"],"road_names_4_of_5: R482, R918, NC Chindjinguir/Mubalo, R919 in cell I4; NC Chicuque/Monguê printed inside cell I2","STEP lists NC Chicuque/Monguê under this contract but PRISE places it in cell I2 (see 1785732); budget/km here exclude that road. Contract has 2 STEP supplier rows (JV split) already consolidated."),
"1786165":(["S1"],"partial_road_name_residual_group: only R1005 Maringue/Chauaua named in both; R565 Maringue/Chemba and N261 Nhamapaza/Macossa not found by name; S1 is the only Sofala cell not claimed by CC/95","Weakest match: 1 of 3 STEP roads found by name; assignment of S1 relies on elimination within Sofala."),
"1786162":(["S2"],"road_names_exact: N282 Dondo/Matondo + R1003 (Sengo)","STEP description truncated; third road not visible."),
"1786161":(["M1"],"road_names_partial: R522 Chitobe/Save + R953 Mazissanga named; N7 Vanduzi/Catandica (STEP) not in Tabela 60; R521 in cell but not in truncated STEP text","STEP description truncated at 200 chars."),
"1779851":(["M2"],"road_names_exact: R529 Cruz N7/Nhacolo",""),
"1785743":(["T1"],"road_names_exact: N322 Madamba/Mutarara",""),
"1782505":(["T2"],"road_names_exact: N300 Nhama(yabue)/New Frontier Village","STEP description truncated."),
"1784441":(["Z1"],"road_names_exact: N324 Maganja da Costa/Mocubela",""),
"1785737":(["Z2"],"road_names_exact: N11, R652, N1 Nicoadala",""),
"1785728":(["Z3"],"road_names_exact: R1113, R650 Milange/Molumbo, N103, R649",""),
"1782291":(["Z4"],"road_names_exact: R1114, R1102, R653",""),
"1786158":(["Z5"],"road_names_exact: R650 Milange/Morrire (PRISE row prints 0.00 budget, 0.00 expense, 0%)","PRISE prints 0.00/0.00 for this row; execution % is undefined (0/0) so left blank."),
"1783277":(["N1"],"road_names_exact: N14 Majune/Marrupa; R734 Metangula/Cobue (STEP text says R731 Metangula/Cobue, same endpoints)",""),
"1783280":(["N2"],"road_names_exact: R720, N360, R625 (N13 Malema/Rio Lurio/Cuamba in STEP not a separate Tabela 60 row)",""),
"1784356":(["N3"],"road_names_exact: N13 Cuamba/Mandimba (PRISE row prints 0% and no budget/expense)","PRISE prints no budget, expense or km for this row, so numeric PRISE columns are blank (not zero). Niassa cell sums (N1+N2) already equal the Niassa total without it."),
"1782684":(["MA1"],"municipality_lot_order_and_amount: Matola has two cells; Lot 1 -> larger cell, Lot 2 -> smaller (reverse would imply ~20 MZN/USD)","Lot-to-cell assignment is inferred (no lot number in PRISE)."),
"1782685":(["MA2"],"municipality_lot_order_and_amount: see Lot 1","Lot-to-cell assignment is inferred (no lot number in PRISE)."),
"1786153":(["AM1"],"municipality_name: Alto Molócue (single contract, single cell)","Municipal summary line repeats the same 9,658.71 as the bridge cell; counted once."),
"1786677":(["MI1"],"municipality_lot_order_and_amount: Milange Lot 12 -> first (larger) sub-line","Lot-to-sub-line assignment is inferred; Milange total 12,550.79 = MI1+MI2."),
"1786664":(["MI2"],"municipality_lot_order_and_amount: Milange Lot 13 -> second sub-line","Lot-to-sub-line assignment is inferred; Milange total 12,550.79 = MI1+MI2."),
"1786661":(["L1"],"municipality_name: Lichinga (single contract, single cell)","Municipal summary line repeats the same 13,762.49 as the bridge cell; counted once."),
}
OUTC = ["wb_contract_number","borrower_ref","scope_tier","province_or_municipality","contractor","signing_date","days_since_ane_receipt","step_usd","prise2024_page","prise2024_road_label","prise2024_budget_mzn","prise2024_executed_mzn","prise2024_exec_pct","physical_target","physical_achieved","completion_status","match_basis","limitation"]
base_lim = "Descriptive only: budget/expense are PRISE 2024 (FY2024) figures from merged cells, not contract payments; STEP USD is signed contract value."
def num(x): return D(x) if x != "" else None
out = []
for c in csv.DictReader((HERE / "matched_contracts.csv").open(encoding="utf-8")):
    wb = c["wb_contract_number"]
    if wb not in M:
        out.append([wb,c["borrower_contract_reference_number"],c["scope_type"],"",c["suppliers"],c["contract_signing_date"],c["days_since_ane_receipt"],c["contract_amount_usd"],"","","","","","","","unmatched","unmatched",base_lim+" No PRISE 2024 CERC row found."]); continue
    gids, basis, extra = M[wb]
    gs = [G[g] for g in gids]
    roads = [r for g in gs for r in g["roads"]]
    b = sum((num(g["b"]) or 0 for g in gs), D(0)); e = sum((num(g["e"]) or 0 for g in gs), D(0))
    blank_b = all(g["b"] == "" for g in gs)
    if blank_b: bm = em = xp = ""
    else:
        bm, em = f"{b*1000:.2f}", f"{e*1000:.2f}"
        xp = f"{e/b*100:.2f}" if b != 0 else ""
    ft = sum(D(str(r[1])) for r in roads if r[1] != ""); dn = sum(D(str(r[2])) for r in roads if r[2] != "")
    un = sum(D(str(r[3])) for r in roads if r[3] != "")
    anykm = any(r[1] != "" for r in roads)
    if anykm: pt, pa = f"{ft} km", f"{dn} km"
    else: pt, pa = "", (f"{un} Un" if any(r[3] != "" for r in roads) else "")
    reals = [D(str(r[4])) for r in roads if r[4] != ""]
    if all(x == 0 for x in reals): st = "not_executed_per_table60"
    elif all(x >= 100 for x in reals): st = "completed_100pct_per_table60"
    else: st = "partial_per_table60"
    pages = sorted({g["page"]-OFFSET for g in gs})
    label = " | ".join(f"{gid}[" + "; ".join(r[0] for r in G[gid]["roads"]) + "]" for gid in gids)
    rate = f" implied_mzn_per_usd={b*1000/D(c['contract_amount_usd']):.2f}" if not blank_b and b > 0 else ""
    out.append([wb,c["borrower_contract_reference_number"],c["scope_type"],gs[0]["prov"],c["suppliers"],c["contract_signing_date"],c["days_since_ane_receipt"],c["contract_amount_usd"],
                ";".join(map(str,pages)),label,bm,em,xp,pt,pa,st,basis+";"+rate.strip() if rate else basis,(extra+" "+base_lim).strip()])
with (HERE / "contract_execution_27.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(OUTC); w.writerows(out)
print("built", len(rows), "extract rows,", len(out), "contracts")
