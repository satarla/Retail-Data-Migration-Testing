
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
REPORT_DIR = BASE_DIR / "reports"

REPORT_FILES = {
    "Advanced Validation": "advanced_validation_report.xlsx",
    "Schema Validation": "schema_validation_report.xlsx",
    "Data Type Validation": "data_type_validation_report.xlsx",
    "Referential Integrity": "referential_integrity_report.xlsx"
}

summary = []

output_file = REPORT_DIR / "consolidated_etl_test_report.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    for sheet_name, file_name in REPORT_FILES.items():

        file_path = REPORT_DIR / file_name

        print(f"\nReading report: {file_name}")

        if not file_path.exists():
            print("Report not found. Skipping.")
            continue

        excel_file = pd.ExcelFile(file_path)

        # Read every sheet from the source report
        for source_sheet in excel_file.sheet_names:

            df = pd.read_excel(
                file_path,
                sheet_name=source_sheet
            )

            safe_sheet_name = (
                f"{sheet_name[:15]}_{source_sheet[:12]}"
            )[:31]

            df.to_excel(
                writer,
                sheet_name=safe_sheet_name,
                index=False
            )

            # Identify the status column and prepare summary
            status_column = next(
                (col for col in df.columns if str(col).lower() == "status"),
                None
            )

            if status_column:
                counts = df[status_column].value_counts()

                summary.append({
                    "Validation_Type": sheet_name,
                    "Sheet_Name": source_sheet,
                    "PASS": int(counts.get("PASS", 0)),
                    "FAIL": int(counts.get("FAIL", 0)),
                    "Total": len(df)
                })

    summary_df = pd.DataFrame(summary)

    if not summary_df.empty:
        summary_df.to_excel(
            writer,
            sheet_name="Overall Summary",
            index=False
        )

print("\nConsolidated ETL report generated:")
print(output_file)
