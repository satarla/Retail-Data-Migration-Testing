
print("DATA RECONCILIATION STARTED")

import pandas as pd
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / "data"
report_dir = base_dir / "reports"

report_dir.mkdir(parents=True, exist_ok=True)

source = pd.read_csv(data_dir / "customers.csv")
target = pd.read_csv(data_dir / "target_customers.csv")

print("Source customer count:", len(source))
print("Target customer count:", len(target))

difference = len(source) - len(target)

report = pd.DataFrame([{
    "Table": "customers",
    "Source_Count": len(source),
    "Target_Count": len(target),
    "Difference": difference,
    "Status": "PASS" if difference == 0 else "FAIL"
}])

output = report_dir / "data_reconciliation_report.xlsx"
report.to_excel(output, index=False)

print("\nRESULT:")
print(report.to_string(index=False))
print("\nExcel report created:", output)
