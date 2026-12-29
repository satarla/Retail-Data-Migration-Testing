
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

input_file = REPORT_DIR / "full_source_target_validation.xlsx"

if not input_file.exists():
    raise FileNotFoundError(
        "Validation report not found. Run full_source_target_validation.py first."
    )

df = pd.read_excel(input_file)

summary = (
    df.groupby(["table", "status"])
    .size()
    .unstack(fill_value=0)
    .reset_index()
)

summary["overall_status"] = summary.apply(
    lambda row: "PASS"
    if all(row.get(col, 0) == 0 for col in [
        "FAIL", "MISSING_IN_TARGET", "EXTRA_IN_TARGET"
    ])
    else "FAIL",
    axis=1
)

output_file = REPORT_DIR / "migration_summary.xlsx"

with pd.ExcelWriter(output_file) as writer:
    df.to_excel(writer, sheet_name="Detailed Results", index=False)
    summary.to_excel(writer, sheet_name="Migration Summary", index=False)

print("\nMigration Summary:")
print(summary.to_string(index=False))
print(f"\nReport saved: {output_file}")

