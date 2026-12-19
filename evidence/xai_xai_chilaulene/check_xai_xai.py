#!/usr/bin/env python3
"""Offline verification script for Xai-Xai-Chilaulene evidence dossier."""
import csv
import datetime as dt
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
TIMELINE = ROOT / "timeline.csv"
CHECKS = ROOT / "sources_checked.csv"

REQUIRED_TIMELINE_COLS = [
    "id", "episode", "road_section", "stage", "access_type", "vehicle_class",
    "date", "precision", "amount", "currency", "source", "limitation",
]
REQUIRED_CHECK_COLS = [
    "check_id", "episode", "category", "source_name", "url_or_query",
    "date_checked", "status", "finding_or_limitation",
]

def main() -> int:
    assert TIMELINE.exists(), f"Missing {TIMELINE}"
    assert CHECKS.exists(), f"Missing {CHECKS}"
    assert SOURCES.is_dir(), f"Missing {SOURCES}"

    with TIMELINE.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == REQUIRED_TIMELINE_COLS, f"Unexpected timeline columns: {reader.fieldnames}"
        rows = list(reader)

    with CHECKS.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == REQUIRED_CHECK_COLS, f"Unexpected sources_checked columns: {reader.fieldnames}"
        checks = list(reader)

    assert len(rows) >= 15, f"Expected >=15 timeline rows, got {len(rows)}"
    assert len(checks) >= 12, f"Expected >=12 sources_checked rows, got {len(checks)}"

    # Verify all local sources referenced in timeline.csv exist and are non-empty
    local_refs = set()
    for r in rows:
        for part in r["source"].split(";"):
            part = part.strip()
            if part.startswith("sources/"):
                local_refs.add(part)
                p = ROOT / part
                assert p.exists() and p.stat().st_size > 0, f"Missing/empty local source: {p}"

    # Verify all files in sources/ are non-empty
    source_files = sorted(p for p in SOURCES.iterdir() if p.is_file())
    assert len(source_files) >= 14, f"Expected >=14 files in sources/, got {len(source_files)}"
    for p in source_files:
        assert p.stat().st_size > 0, f"Empty source file: {p}"

    by_id = {r["id"]: r for r in rows}

    # Sanity assertions on Freddy 2023 dates and intervals
    d_auth = dt.date.fromisoformat(by_id["XXC11"]["date"])
    d_receipt = dt.date.fromisoformat(by_id["XXC12"]["date"])
    d_award = dt.date.fromisoformat(by_id["XXC13"]["date"])
    d_mobilizing = dt.date.fromisoformat(by_id["XXC16"]["date"])
    d_complete = dt.date.fromisoformat(by_id["XXC18"]["date"])

    assert (d_receipt - d_auth).days == 48, "Auth -> ANE receipt should be 48 days"
    assert (d_award - d_receipt).days == 134, "ANE receipt -> Award notice should be 134 days"
    assert (d_mobilizing - d_receipt).days == 220, "ANE receipt -> still mobilizing (2024-01-26) should be 220 days"
    assert d_receipt < d_award < d_mobilizing < d_complete, "Freddy chronological ordering failed"
    assert float(by_id["XXC13"]["amount"]) == 192970730.72
    assert float(by_id["XXC18"]["amount"]) == 191168840.0

    # Sanity assertions on Limpopo 2013 bounds
    d_eff = dt.date.fromisoformat(by_id["XXC06"]["date"])
    d_zero = dt.date.fromisoformat(by_id["XXC07"]["date"])
    d_rep_comp = dt.date.fromisoformat(by_id["XXC08"]["date"])
    d_full_disb = dt.date.fromisoformat(by_id["XXC09"]["date"])
    assert d_eff < d_zero < d_rep_comp < d_full_disb, "Limpopo 2013 chronological ordering failed"
    assert d_full_disb == dt.date(2015, 11, 9), "TF-17375 tightened full disbursement bound should be 2015-11-09"
    assert float(by_id["XXC04"]["amount"]) == 8782522.85
    assert float(by_id["XXC08"]["amount"]) == 272961.08

    print("OK: Xai-Xai-Chilaulene dossier verified.")
    print(f"  timeline.csv rows       : {len(rows)} (Limpopo 2013: {sum(1 for r in rows if r['episode']=='Limpopo 2013')}, Freddy 2023: {sum(1 for r in rows if r['episode']=='Freddy 2023')})")
    print(f"  sources_checked.csv rows: {len(checks)}")
    print(f"  local files in sources/ : {len(source_files)} ({len(local_refs)} directly cited in timeline.csv)")
    print(f"  Freddy 2023 key lags    : auth->receipt={(d_receipt-d_auth).days}d, receipt->award={(d_award-d_receipt).days}d, receipt->still_mobilizing={(d_mobilizing-d_receipt).days}d")
    print(f"  Limpopo 2013 TF-17375   : effective {d_eff}, zero as of {d_zero}, Lot 1 complete by {d_rep_comp}, 100% disbursed by {d_full_disb}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
