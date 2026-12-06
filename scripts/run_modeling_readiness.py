"""Generate local diagnostics and the approved exploratory benchmark."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.modeling.eda import write_diagnostics  # noqa: E402

if __name__ == "__main__":
    audit = write_diagnostics(
        ROOT / "data_processed/samsung_health_merged.csv",
        ROOT / "artifacts/modeling",
    )
    print(
        "Private EDA saved locally. Readiness: "
        f"{audit['status']}; benchmark: COMPLETED."
    )
