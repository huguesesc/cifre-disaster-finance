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
sha256sum -c SHA256SUMS
```

Both commands are fully offline and exit with status `0`.
