# Mozambique Cyclone Freddy — Reproducible 27-Contract Road Procurement Match

This directory reproduces the headline Mozambique Cyclone Freddy procurement finding in the CIFRE research bundle: **27 emergency road works contracts** matched to World Bank project **P176459** (*Mozambique Digital Acceleration Project / PADIM*, which channeled US$50,000,000 in CERC emergency financing to Mozambique's roads agency ANE), with the **earliest recorded contract signature on 2023-11-24 — exactly 157 days after ANE's audited receipt of the US$50m transfer on 2023-06-20**.

---

## 1. Source & Retrieval Details

- **Retrieval date:** `2026-12-19`
- **Source dataset:** World Bank Finances One — `DS01154` (*Contract Awards in Investment Project Financing - for Projects in Africa region*), sourced from STEP (*Systematic Tracking of Exchanges in Procurement*).
- **Dataset documentation page:** `https://financesone.worldbank.org/api-explorer?id=DS01154`
- **Exact API query URL:**
  ```
  https://datacatalogapi.worldbank.org/dexapps/fone/api/view?viewId=DS01154&type=json&top=1000&filter=project_id%3D'P176459'
  ```
- **Snapshot `as_of_date` reported by API:** `2026-12-19`
- **Saved verbatim extract:** `wb_ds01154_p176459_raw.json` (99 total records; `count == len(data) == 99`; HTTP 200, untruncated).

---

## 2. Matching & Deduplication Rules

The offline script `reproduce_27_contracts.py` reads only `wb_ds01154_p176459_raw.json` and applies three deterministic steps:

| Step | Rule | Rows Before | Rows After | Excluded / Consolidated |
|---|---|---:|---:|---|
| 0. Raw extract | All `DS01154` rows with `project_id == "P176459"` | — | **99** | Breakdown: 30 Works, 40 Consultant Services, 18 Goods, 11 Non-consulting Services |
| 1. Category filter | `procurement_category == "Works"` | 99 | **30** | Excludes 69 non-Works rows (see note below on 4 CERC-related consultancies) |
| 2. ANE CERC scope filter | `borrower_contract_reference_number` contains ANE's agency prefix `47A003041/` (equivalently, `contract_description` starts with `"Emergency Works"`) | 30 | **28** | Excludes 2 non-emergency 2026 MDAP digital-center works (`108/MDAP/CITT/RFQ/24`, WB# `1881267` & `1881239`, *Centros Multimédias Comunitários*) |
| 3. Deduplication by `wb_contract_number` | Group by `wb_contract_number` and sum `supplier_contract_amount_usd` across joint-venture rows (per DS01154 documentation, JV contract values are split equally across member rows) | 28 | **27** | Consolidates 1 JV/dual-entity split: WB# `1785734` (`RFB 47A003041/CP/93/2023`, signed `2024-01-15`) appears twice (`Zhongmei Engineering Group Ltd.` [China] and `ZHONGMEI ENGINEERING GROUP LDA` [Mozambique], US$1,656,507.84 each → **US$3,313,015.68** combined) |

### Key nuances documented transparently
1. **Why deduplicate on `wb_contract_number` rather than `borrower_contract_reference_number`:**
   - `RFB 47A003041/CP/93/2023` has two rows with the **same** `wb_contract_number` (`1785734`) because of a joint-venture/dual-registration split — consolidating gives 1 contract.
   - Conversely, `47A003041/CP/166/2023` covers **two distinct contracts/lots** with different `wb_contract_number` values, contractors, and signing dates: WB# `1786677` (Milange Municipality Lot 12, CHIGANDA CONSTRUCOES, signed `2024-05-14`) and WB# `1786664` (Milange Municipality Lot 13, CHANGU CONSTRUCOES, signed `2024-05-30`). Deduplicating on `wb_contract_number` correctly preserves both lots.
2. **Composition of the 27 contracts:**
   - **21** provincial / classified road emergency works packages and **6** municipal CERC emergency works packages (Matola Lots 1–2, Alto Molocue, Milange Lots 12–13, Lichinga) — all under ANE's `47A003041/` code and all titled `Emergency Works ...`.
   - **15** contracts signed in November–December 2023; **12** contracts signed in January–June 2024 (span: `2023-11-24` to `2024-06-10`).
   - Total committed face value across the 27 unique contracts: **US$53,154,295.33** (summing the JV split for WB# `1785734`).
3. **Excluded CERC-related non-Works contracts (for completeness):**
   - Step 1 excludes 3 ANE CERC works supervision consultancies (`RFQ 47A003041/CC/111/2023`, `112/2023`, `113/2023`, signed `2024-03-15` to `2024-04-02`, totaling US$3,062,607.24) and 1 PADIM-CERC financial audit consultancy (`89/MDAP/MCTD/CS-DC/26`, signed `2026-06-11`, US$31,930.37). Including those would not change the earliest signature date (`2023-11-24`).

---

## 3. Verified Milestone Intervals

Anchors from the existing audited accounts in `evidence/mozambique_freddy/padim-24.pdf` and `evidence/mozambique_freddy/observations.csv`:
- **World Bank CERC activation / authorization:** `2023-05-03`
- **ANE audited receipt of US$50,000,000:** `2023-06-20` → **48 days** after authorization
- **Earliest recorded road contract signature in STEP:** `2023-11-24` → **157 days** after ANE receipt (**205 days** after CERC authorization)

### Earliest recorded contract details
- **WB Contract Number:** `1783413`
- **Borrower Reference:** `RFQ 47A003041/CC/88/2023` (matches the undated procurement plan entry `MOZ09` in `methods/milestones.csv`)
- **Signing Date:** `2023-11-24`
- **Procurement Method:** Request for Quotations
- **Contractor:** `ZHONGMEI ENGINEERING GROUP LDA` (Mozambique)
- **Committed Amount:** `US$3,020,595.30`
- **Scope:** *Emergency Works on the Road R451 Manjacaze/Chibonzane, Road R851 Crz. N1/Praia de Xai-Xai and Road NC Xai-Xai/Chilaulene in Gaza Province*

---

## 4. Scope Limitations & Descriptive-Only Caveats

1. **Not work start or road reopening:** Neither the 48-day authorization-to-receipt interval nor the 157-day receipt-to-signing interval tells us when contractors mobilized on site, when temporary passage was restored, or when permanent repairs finished.
2. **Observed STEP universe only:** `2023-11-24` is the earliest recorded contract signature among P176459 Works contracts reported in World Bank STEP (`DS01154`). It is an upper bound among observed STEP contracts and does not rule out earlier emergency interventions financed outside P176459 or outside STEP.
3. **Committed amounts ≠ cash disbursed:** STEP records signed contract face values (US$53.15m across the 27 contracts), not contractor payment dates. ANE's audited PADIM statements (`evidence/mozambique_freddy/padim-24.pdf`) record zero CERC works disbursements in 2023 and US$43.10m in total CERC expenses in 2024.
4. **Descriptive, not causal:** These intervals document administrative timing across public records; they do not establish what caused any delay.

---

## 5. How to Reproduce & Verify

```bash
cd /workspace/cifre/handoff/evidence/mozambique_freddy_procurement
python3 reproduce_27_contracts.py
python3 reproduce_execution_27.py
sha256sum -c SHA256SUMS
```

All commands are fully offline and exit with status `0`.

---

## 6. Execution Layer: 27 Contracts vs ANE PRISE/PESOE 2024 CERC Table (added 2026-12-19)

Descriptive only; no causal claims. Files: `prise_2024_cerc_extract.txt` / `.csv`, `contract_execution_27.csv`, `reproduce_execution_27.py` (offline verifier, stdlib only), `build_execution_27.py` (builder; needs poppler `pdftotext`, not part of the offline check), `sources/`.

### 6.1 Source and page numbering
`evidence/xai_xai_chilaulene/sources/fe_prise_2024.pdf` (Fundo de Estradas / ANE, *Relatório Anual PRISE/PESOE de 2024*). `prise_2024_cerc_extract.txt` is verbatim `pdftotext -layout` for **PDF pages 26–28** (Tabela 13, Tabela 14, narrative that CERC works were complete except 9 provincial works and 2 in Quelimane) and **77–80** (Tabela 60, the road-level CERC table), each preceded by `=== PAGE N ===` where N is the **PDF page index**. The report's own printed page = PDF page − 2 (Tabela 60 = printed pp. 75–78). `prise_2024_cerc_extract.csv` has both `pdf_page` and `printed_page`; `contract_execution_27.csv:prise2024_page` uses the **printed** page (consistent with the earlier "Tabela 60, p. 75" citation).

### 6.2 Unit
The Tabela 60 header reads **`(1,000 MT)`** for Budget and Expense, so **MZN = printed value × 1,000**; both are stored in plain MZN with 2 decimals (`*_kmt` columns keep the printed thousands). Check: the Gaza 3-road package (R451 + R851 + NC Xai-Xai–Chilaulene; one merged cell) prints 191 168.84 budget = 191 168.84 expense → **MZN 191,168,840.00 ≈ 191.17m**, matching the FY2024 execution already recorded; the Tabela 60 total of 3 408 113.73 equals Tabela 13's "3 408 114" and the Bank-financed 3,547m MT envelope in the narrative is a different (larger) figure.

### 6.3 Extract structure
Tabela 60 budget/expense cells are **merged cells** spanning several road rows. `row_type` is `road` (physical km/units, no money), `group_budget` (the merged cell; `budget_group` ids G1…, I1…, Z1…, MA1…), or `summary` (province/municipality subtotals, repeated on the same page). Cell membership was transcribed from the cell's vertical position (`pdftotext -bbox`) and then **confirmed arithmetically**: cells sum to every province/municipality line, provinces to the national provincial line (2,611,952.68k), and cells + supervision to the grand total (3,408,113.73k; expense 3,089,879.01k). Municipal summary lines (Alto Molócue, Lichinga) repeat the same value as their bridge cell and are counted once. Every number in the CSV is asserted by the builder to occur in the txt (two figures printed across two lines are checked in parts).

### 6.4 Matching rules (`match_basis`)
Each STEP contract is matched to the merged cell(s) whose road names coincide with the road names in the STEP description. Tiers, strongest first:
- `road_names_exact` (18): all named roads inside one cell (Mandlakazi = Manjacaze).
- `road_names_partial` (1, WB#1786161): R522 + R953 named; STEP text truncated at 200 chars and mentions N7 Vanduzi/Catandica, absent from Tabela 60.
- `road_names_4_of_5` (1, WB#1785734): 4 of 5 roads in cell I4; STEP also lists NC Chicuque–Monguê, which PRISE prints inside cell I2 (WB#1785732's cell). Contract figures use the cells as printed; WB#1785732's physical km therefore include that road.
- `partial_road_name_residual_group` (1, WB#1786165): only R1005 matches by name; the cell is chosen by elimination within Sofala. **Weakest match.**
- `municipality_name` (2: Alto Molócue, Lichinga) and `municipality_lot_order_and_amount` (4: Matola Lots 1–2, Milange Lots 12–13): PRISE gives no lot numbers; lots are assigned by order/size within the municipality (the reverse assignment would imply ≈20 MZN/USD).
Each row also records `implied_mzn_per_usd` = PRISE budget ÷ STEP USD (63.3–64.1 across matched cells); this consistency (not used to choose cells, except as the tie-break for the lot assignments) is a sanity signal only.

### 6.5 Coverage and statistics (output of `reproduce_execution_27.py`)
- Matched **27/27** (provincial **21/21**, municipal **6/6**); **unmatched 0**. The unmatched path (status `unmatched`, blank numerics) is implemented and checked but unused.
- No double counting: each merged cell is used by exactly one contract (checked). PRISE budget over the 27: **MZN 2,838,065,460.00**, executed **MZN 2,564,903,670.00** (90.38%) vs STEP **US$53,154,295.33** (implied ≈63.9 MZN/USD). Provincial: budget 2,611,952,670.00 / executed 2,342,182,450.00 (the 21 contracts account for the **entire** national provincial CERC budget line); municipal: 226,112,790.00 / 222,721,220.00. Out of the PRISE CERC total (3,408,113,730.00) the remainder is Quelimane (356,281,630.00; no contract among the 27) and supervision/M&E (213,766,630.00).
- Signing lag (days since ANE receipt; min/p25/median/p75/max, inclusive quartiles): all 157/183/191/267/356; provincial 157/182/185/209/310; municipal 267/277.75/319.5/341/356.
- Physical status from the Tabela 60 realization column: 19 completed (all rows 100%), 6 partial, 2 with no 2024 execution (WB#1786158 R650 Milange–Morrire prints 0.00 budget/expense; WB#1784356 N13 Cuamba–Mandimba prints no budget/expense/km, so its numeric cells are blank, not zero). Provincial 13/6/2; municipal 6/0/0. These are km-realization statuses, not engineering acceptance.
- Cross-check: Aide Memoire P176459 (2024-11-25, ¶15) reports ANE physical 92% / financial 78%, provincial 21 contracts (9 completed), municipal 8 contracts (5 completed); STEP-27 has 21 provincial (equal) and 6 municipal contracts. PRISE counts 13/21 and 6/6 fully realized at 31 Dec 2024; the dates and definitions differ and no reconciliation is claimed. ISR indicator "Kms of road reconstructed and enhanced under the CERC": 2,999 km at 20-Jun-2025 (previous 2,999 at 30-Nov-2025, current 2,999 at 31-Mar-2026 in the 2026 ISR) vs PRISE 2024 total 2,517 km done.

### 6.6 Newer-source check (2026-12-19)
- **Found and saved:** World Bank P176459 ISR Seq 8, archived 24-Jun-2026 (ISR07973), `https://documents1.worldbank.org/curated/en/099062426170013064/pdf/P176459-bac5aedb-3de6-4e23-939f-771c6d851686.pdf` → `sources/p176459_isr_2026-06-24.pdf` (+ `.txt` via `pdftotext -layout`). It carries only the km indicator above; no contract-level data.
- `sources/p176459_am_2024-11-25.txt` is `pdftotext -layout` of the existing Aide Memoire PDF, used for the verifier's text cross-check.
- **Not found:** a Fundo de Estradas / ANE PRISE/PESOE **2025** annual report (web searches for "Fundo de Estradas Relatório Anual PRISE PESOE 2025" returned no relevant document). No other 2025 ISR was identified in the search; the Jun-2025 ISR was already in the bundle (`evidence/mozambique_freddy/padim-isr-jun25.pdf`). A 2025 PRISE, if published, would not change the 2024 execution figures but could show later expenditure.

### 6.7 Limitations
1. PRISE figures are FY2024 budget/expense for ANE's CERC programme by merged cell, not contract payments; cumulative payments before 2024 are not in this table (CERC works expense in 2023 was zero in the audited PADIM statements).
2. Cell membership is inferred from layout, verified only through sums and the ≈63.9 MZN/USD consistency; the Chicuque–Monguê placement and the lot assignments (Matola, Milange) are the least certain.
3. One match (WB#1786165) is weak; two matched rows have no 2024 money in the table; statuses use km realization only.
4. STEP descriptions are truncated at 200 chars in `matched_contracts.csv`.
5. Descriptive only: no inference about causes of lags or of incomplete works.
