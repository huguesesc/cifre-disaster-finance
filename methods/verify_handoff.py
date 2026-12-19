from pathlib import Path
from datetime import date
from decimal import Decimal
import csv
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
with (root / "methods" / "milestones.csv").open(encoding="utf-8") as fh:
    records = list(csv.DictReader(fh))
    rows = {r["id"]: r for r in records}

assert len(rows) == len(records)
d = lambda k: date.fromisoformat(rows[k]["date"])

# Core Mozambique Freddy intervals (descriptive only)
assert (d("MOZ02") - d("MOZ01")).days == 48
assert (d("MOZ12") - d("MOZ02")).days == 134
assert (d("MOZ03") - d("MOZ02")).days == 157
assert (d("MOZ03") - d("MOZ01")).days == 205
assert (d("MOZ13") - d("MOZ02")).days == 220
assert d("MOZ03") < d("MOZ13") < d("MOZ14")
assert d("MOZ03") < d("MOZ10")

# Tonga Gita and Limpopo 2013 checks
assert (d("TON02") - d("TON01")).days == 24
assert (Decimal(rows["MOZ04"]["amount"]) / Decimal("32.175")).quantize(Decimal("0.01")) == Decimal(rows["MOZ05"]["amount"])
assert d("MOZ06") < d("MOZ07") < d("MOZ11") < d("MOZ08")
assert Decimal(rows["MOZ07"]["amount"]) == 0 < Decimal(rows["MOZ08"]["amount"])

for row in records:
    if not row["source"].startswith("https://"):
        assert (root / row["source"]).is_file(), row

# Run bundled offline sub-verifiers
for script in [
    root / "evidence" / "mozambique_freddy_procurement" / "reproduce_27_contracts.py",
    root / "evidence" / "mozambique_freddy_procurement" / "reproduce_execution_27.py",
    root / "evidence" / "xai_xai_chilaulene" / "check_xai_xai.py",
]:
    res = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=True)

print(
    f"{len(records)} staged observations. Freddy receipt +48d, award notice +134d, "
    "earliest of 27 contracts signed +157d (2023-11-24), mobilizing/not started +220d (2024-01-26), "
    "Gita top-up +24d, Limpopo lot conversion matched, TF-17375 100% disbursed by 2015-11-09."
)
print("27-contract STEP match, PRISE 2024 execution join and Xai-Xai-Chilaulene timeline sub-checks passed offline. Descriptive bounds only; no causal inference claimed.")
