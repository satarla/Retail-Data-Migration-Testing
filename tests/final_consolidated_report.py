
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

REPORT_FILES = {
    "Source Target": "full_source_target_validation.xlsx",
    "Primary Key": "primary_key_validation_report.xlsx",
    "NULL Validation": "null_validation_report.xlsx",
    "Referential Integrity": "full_referential_integrity_report.xlsx",
    "Data Type": "full_data_type_validation_report.xlsx"
}

output_file = REPORT_DIR / "final_migration_testing_report.xlsx"

summary = []

with pd.ExcelWriter(output_file) as writer:

    for test_name, filename in REPORT_FILES.items():

        file_path = REPORT_DIR / filename

        if not file_path.exists():
            print(f"Missing report: {filename}")
            continue

        df = pd.read_excel(file_path)

        df.to_excel(
            writer,
            sheet_name=test_name[:31],
            index=False
        )

        if "status" in df.columns:
            counts = df["status"].value_counts()

            passed = int(counts.get("PASS", 0))
            failed = int(counts.get("FAIL", 0))

            summary.append({
                "Test Type": test_name,
                "Passed": passed,
                "Failed": failed,
                "Overall Status": "PASS" if failed == 0 else "FAIL"
            })

    summary_df = pd.DataFrame(summary)

    summary_df.to_excel(
        writer,
        sheet_name="Overall Summary",
        index=False
    )

print("\nFINAL MIGRATION TESTING SUMMARY")
print(summary_df.to_string(index=False))

print(f"\nFinal report saved: {output_file}")

