#!/usr/bin/env python3
"""Offline reproduction of the Mozambique Cyclone Freddy 27-contract road procurement match.

Reads ONLY the saved verbatim World Bank Finances One (DS01154 / STEP) JSON extract
for P176459 (Mozambique Digital Acceleration Project / PADIM), applies documented
matching and deduplication rules, writes matched_contracts.csv, and verifies the
48-day (authorization -> ANE receipt) and 157-day (ANE receipt -> earliest recorded
road contract signature) intervals.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW_JSON = HERE / "wb_ds01154_p176459_raw.json"
OUT_CSV = HERE / "matched_contracts.csv"

# Anchors from audited PADIM financial statements (evidence/mozambique_freddy/padim-24.pdf)
# and evidence/mozambique_freddy/observations.csv:
CERC_AUTH_DATE = date(2023, 5, 3)       # World Bank CERC activation/authorization letter
ANE_RECEIPT_DATE = date(2023, 6, 20)    # ANE audited receipt of US$50,000,000 CERC allocation
ANE_REF_PREFIX = "47A003041/"           # ANE (Administração Nacional de Estradas) borrower code


def parse_iso_date(raw: str) -> date:
    if not raw or len(raw) < 10:
        raise ValueError(f"Missing or malformed contract_signing_date: {raw!r}")
    return date.fromisoformat(raw[:10])


def main() -> None:
    payload = json.loads(RAW_JSON.read_text(encoding="utf-8"))
    rows = payload["data"]
    assert payload["count"] == len(rows), (
        f"Snapshot count mismatch: header says {payload['count']}, got {len(rows)}"
    )
    assert {r["project_id"] for r in rows} == {"P176459"}, "Unexpected project_id in extract"

    as_of_dates = sorted({str(r.get("as_of_date", ""))[:10] for r in rows})
    cat_counts = Counter(r["procurement_category"] for r in rows)

    # Step 1: Restrict to Works contracts
    works_rows = [r for r in rows if r["procurement_category"] == "Works"]

    # Step 2: Restrict to ANE CERC emergency road works (borrower code 47A003041/)
    ane_rows = [
        r for r in works_rows
        if ANE_REF_PREFIX in str(r.get("borrower_contract_reference_number") or "")
    ]
    excluded_works = [
        r for r in works_rows
        if ANE_REF_PREFIX not in str(r.get("borrower_contract_reference_number") or "")
    ]

    # Consistency check: every ANE Works row also begins with "Emergency Works"
    assert all(
        str(r.get("contract_description") or "").startswith("Emergency Works")
        for r in ane_rows
    ), "Found ANE Works row whose description does not start with 'Emergency Works'"
    assert not any(
        str(r.get("contract_description") or "").startswith("Emergency Works")
        for r in excluded_works
    ), "Excluded Works row unexpectedly starts with 'Emergency Works'"

    # Step 3: Deduplicate by wb_contract_number (re-aggregating equal JV splits per DS01154 docs)
    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in ane_rows:
        grouped[str(r["wb_contract_number"])].append(r)

    dedup_rows = []
    jv_splits = []
    for wb_num, grp in grouped.items():
        signing_dates = {parse_iso_date(x["contract_signing_date"]) for x in grp}
        assert len(signing_dates) == 1, f"Conflicting signing dates for WB#{wb_num}: {signing_dates}"
        signing_date = next(iter(signing_dates))

        refs = {str(x.get("borrower_contract_reference_number") or "").strip() for x in grp}
        assert len(refs) == 1, f"Conflicting borrower refs for WB#{wb_num}: {refs}"
        ref = next(iter(refs))

        methods = {str(x.get("procurement_method") or "").strip() for x in grp}
        assert len(methods) == 1, f"Conflicting methods for WB#{wb_num}: {methods}"
        method = next(iter(methods))

        descs = {
            " ".join(str(x.get("contract_description") or "").split())
            for x in grp
        }
        assert len(descs) == 1, f"Conflicting descriptions for WB#{wb_num}: {descs}"
        desc = next(iter(descs))

        total_usd = sum(Decimal(str(x["supplier_contract_amount_usd"])) for x in grp)
        suppliers = sorted({str(x.get("supplier") or "").strip() for x in grp})
        supplier_countries = sorted({str(x.get("supplier_country") or "").strip() for x in grp})

        if len(grp) > 1:
            jv_splits.append((wb_num, ref, len(grp), suppliers, total_usd))

        scope_type = "municipal_cerc_works" if "Municipality" in desc else "provincial_road_works"
        dedup_rows.append(
            {
                "wb_contract_number": wb_num,
                "borrower_contract_reference_number": ref,
                "contract_signing_date": signing_date.isoformat(),
                "days_since_cerc_authorization": (signing_date - CERC_AUTH_DATE).days,
                "days_since_ane_receipt": (signing_date - ANE_RECEIPT_DATE).days,
                "procurement_method": method,
                "scope_type": scope_type,
                "supplier_row_count": len(grp),
                "suppliers": " ; ".join(suppliers),
                "supplier_countries": " ; ".join(supplier_countries),
                "contract_amount_usd": f"{total_usd:.2f}",
                "contract_description": desc,
            }
        )

    dedup_rows.sort(
        key=lambda r: (r["contract_signing_date"], int(r["wb_contract_number"]))
    )

    # Write clean summary CSV
    fieldnames = [
        "wb_contract_number",
        "borrower_contract_reference_number",
        "contract_signing_date",
        "days_since_cerc_authorization",
        "days_since_ane_receipt",
        "procurement_method",
        "scope_type",
        "supplier_row_count",
        "suppliers",
        "supplier_countries",
        "contract_amount_usd",
        "contract_description",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(dedup_rows)

    # Core assertions reproducing the headline figures
    days_auth_to_receipt = (ANE_RECEIPT_DATE - CERC_AUTH_DATE).days
    earliest = dedup_rows[0]
    earliest_date = date.fromisoformat(earliest["contract_signing_date"])
    days_receipt_to_earliest = (earliest_date - ANE_RECEIPT_DATE).days
    days_auth_to_earliest = (earliest_date - CERC_AUTH_DATE).days
    total_committed_usd = sum(Decimal(r["contract_amount_usd"]) for r in dedup_rows)

    assert len(rows) == 99, f"Expected 99 raw rows, got {len(rows)}"
    assert len(works_rows) == 30, f"Expected 30 Works rows, got {len(works_rows)}"
    assert len(excluded_works) == 2, f"Expected 2 excluded non-ANE Works rows, got {len(excluded_works)}"
    assert len(ane_rows) == 28, f"Expected 28 ANE emergency Works rows, got {len(ane_rows)}"
    assert len(dedup_rows) == 27, f"Expected 27 deduplicated contracts, got {len(dedup_rows)}"
    assert days_auth_to_receipt == 48, f"Expected 48 days auth->receipt, got {days_auth_to_receipt}"
    assert earliest_date == date(2023, 11, 24), f"Expected earliest 2023-11-24, got {earliest_date}"
    assert days_receipt_to_earliest == 157, f"Expected 157 days receipt->signing, got {days_receipt_to_earliest}"

    # Print transparent audit summary
    print("=== Mozambique Cyclone Freddy (P176459 / PADIM) Procurement Match Reproduction ===")
    print(f"Source file:                 {RAW_JSON.name} (World Bank Finances One DS01154 / STEP)")
    print(f"Snapshot as_of_date:         {', '.join(as_of_dates)}")
    print(f"Total raw P176459 rows:      {len(rows)} ({dict(cat_counts)})")
    print(f"  Step 1 (Works only):       {len(works_rows)} rows")
    print(f"  Step 2 (ANE 47A003041/):   {len(ane_rows)} rows (excluded {len(excluded_works)} non-ANE MDAP CMC works: "
          + ", ".join(str(r['wb_contract_number']) for r in excluded_works) + ")")
    print(f"  Step 3 (dedup by WB#):     {len(dedup_rows)} unique contracts "
          f"({len(ane_rows) - len(dedup_rows)} JV split row(s) consolidated)")
    for wb_num, ref, n_rows, supps, amt in jv_splits:
        print(f"    - Consolidated JV split: WB#{wb_num} ({ref}), {n_rows} rows -> USD {amt:,.2f} ({' ; '.join(supps)})")
    print()
    print("Matched contract composition:")
    prov_n = sum(1 for r in dedup_rows if r["scope_type"] == "provincial_road_works")
    muni_n = sum(1 for r in dedup_rows if r["scope_type"] == "municipal_cerc_works")
    y23 = sum(1 for r in dedup_rows if r["contract_signing_date"].startswith("2023-"))
    y24 = sum(1 for r in dedup_rows if r["contract_signing_date"].startswith("2024-"))
    print(f"  Provincial/classified road packages: {prov_n}")
    print(f"  Municipal CERC emergency packages:   {muni_n}")
    print(f"  Signing date span:                   {dedup_rows[0]['contract_signing_date']} to {dedup_rows[-1]['contract_signing_date']} ({y23} in 2023, {y24} in 2024)")
    print(f"  Sum of committed contract amounts:   USD {total_committed_usd:,.2f}")
    print()
    print("Earliest recorded road contract signature:")
    print(f"  Signing date:              {earliest['contract_signing_date']}")
    print(f"  WB contract number:        {earliest['wb_contract_number']}")
    print(f"  Borrower reference:        {earliest['borrower_contract_reference_number']}")
    print(f"  Procurement method:        {earliest['procurement_method']}")
    print(f"  Contractor:                {earliest['suppliers']}")
    print(f"  Contract amount (USD):     {Decimal(earliest['contract_amount_usd']):,.2f}")
    print(f"  Scope:                     {earliest['contract_description']}")
    print()
    print("Milestone intervals (exact day counts):")
    print(f"  CERC authorization ({CERC_AUTH_DATE}) -> ANE audited receipt ({ANE_RECEIPT_DATE}): {days_auth_to_receipt} days")
    print(f"  ANE audited receipt ({ANE_RECEIPT_DATE}) -> earliest recorded signature ({earliest_date}): {days_receipt_to_earliest} days")
    print(f"  CERC authorization ({CERC_AUTH_DATE}) -> earliest recorded signature ({earliest_date}): {days_auth_to_earliest} days")
    print()
    print("Caveats (descriptive only, not causal):")
    print("  1. Neither the 48-day nor the 157-day interval proves when physical works began or when any road reopened.")
    print("  2. The 2023-11-24 earliest signature is an upper bound among contracts recorded in World Bank STEP (DS01154)")
    print("     for P176459; it does not rule out earlier unrecorded, non-STEP, or non-World-Bank-financed emergency works.")
    print("  3. Contract face values in STEP are committed award amounts, not contractor cash payments; ANE's audited")
    print("     PADIM accounts record zero CERC works outlays in 2023 and USD 43.10m total CERC expenses in 2024.")
    print(f"Wrote {len(dedup_rows)} rows to {OUT_CSV.name}.")


if __name__ == "__main__":
    main()
