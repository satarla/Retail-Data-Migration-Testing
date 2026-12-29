
# Retail Data Migration Testing Project

## 1. Project Overview

This project demonstrates an end-to-end Retail Data Migration Testing process using PostgreSQL, Python, Databricks, SQL, and Excel.

The main objective is to validate data migrated from a PostgreSQL source database to Databricks target tables and ensure data accuracy, completeness, consistency, and integrity.

## 2. Technologies Used

- PostgreSQL
- Python
- Pandas
- Databricks
- SQL
- Power BI
- Visual Studio Code
- Git and GitHub
- Excel

## 3. Project Architecture

```mermaid
flowchart TD
    A[PostgreSQL Source Database] --> B[Source CSV Files]
    B --> C[Python and Pandas]
    C --> D[Databricks Target Tables]
    D --> E[Target CSV Files]
    B --> F[Source-to-Target Validation]
    E --> F
    F --> G[Data Quality Testing]
    G --> H[Excel Validation Reports]
    H --> I[GitHub Repository]
```

## 4. Source Database Tables

The PostgreSQL source database contains four tables:

| Table Name | Primary Key |
|---|---|
| customers | customer_id |
| products | product_id |
| orders | order_id |
| order_items | item_id |

## 5. Target Database Tables

The Databricks target schema is:

`workspace.retail`

Target tables:

- bronze_customers
- bronze_products
- bronze_orders
- bronze_order_items

## 6. Testing Activities

### 6.1 Source-to-Target Validation
- Compare source and target record counts.
- Validate records using primary keys.
- Compare column values.
- Identify missing and extra records.
- Identify data mismatches.

### 6.2 Primary Key Validation
- Check NULL primary keys.
- Identify duplicate primary keys.
- Identify missing target records.
- Identify extra target records.

### 6.3 NULL Validation
- Validate NULL values across source and target columns.
- Identify unexpected missing values.

### 6.4 Referential Integrity Validation
- Validate customer relationships in orders.
- Validate order relationships in order_items.
- Validate product relationships in order_items.
- Identify orphan records.

### 6.5 Data Type Validation
- Compare source and target data types.
- Validate numeric data type compatibility.
- Identify potential data type mismatches.

### 6.6 Automated Test Reporting
- Generate Excel reports using Python and Pandas.
- Consolidate validation results.
- Display passed and failed test counts.

## 7. Latest Validation Results

The following results were obtained from the latest execution of the five validation scripts:

| Test Type | Passed | Failed |
|---|---:|---:|
| Source-to-Target Validation | 57 | 0 |
| Primary Key Validation | 24 | 0 |
| NULL Validation | 36 | 0 |
| Referential Integrity | 6 | 0 |
| Data Type Validation | 18 | 0 |
| **Total** | **141** | **0** |

All 141 reported checks passed in this execution.

Note: These checks compare exported source and target CSV snapshots. They do not represent live database-to-database validation.

## 8. Project Folder Structure

```text
Retail-Data-Migration-Testing/
│
├── data/
│   ├── customers.csv
│   ├── products.csv
│   ├── orders.csv
│   ├── order_items.csv
│   ├── target_customers.csv
│   ├── target_products.csv
│   ├── target_orders.csv
│   └── target_order_items.csv
│
├── src/
│   ├── extract_data.py
│   └── postgres_connection.py
│
├── tests/
│   ├── full_source_target_validation.py
│   ├── primary_key_validation.py
│   ├── null_validation.py
│   ├── full_referential_integrity_validation.py
│   ├── full_data_type_validation.py
│   └── final_consolidated_report.py
│
├── reports/
│   └── final_migration_testing_report.xlsx
│
├── .env.example
├── .gitignore
└── README.md
```

## 9. How to Run the Project

### Step 1: Clone the repository

```bash
git clone https://github.com/satarla/Retail-Data-Migration-Testing.git
```

### Step 2: Navigate to the project folder

```bash
cd Retail-Data-Migration-Testing
```

### Step 3: Install required packages

```bash
pip install pandas psycopg2-binary python-dotenv openpyxl
```

### Step 4: Run validation scripts

```bash
python tests/full_source_target_validation.py
python tests/primary_key_validation.py
python tests/null_validation.py
python tests/full_referential_integrity_validation.py
python tests/full_data_type_validation.py
```

### Step 5: Generate the consolidated report

```bash
python tests/final_consolidated_report.py
```

The final Excel report will be generated in the reports folder.

## 10. Key Learning Outcomes

- Practical experience in ETL testing.
- Source-to-target data validation.
- SQL and PostgreSQL database testing.
- Databricks target data validation.
- Python-based test automation.
- Data quality and integrity testing.
- Automated Excel test reporting.
- Git and GitHub version control.

## 11. Final Project Objective

To demonstrate practical knowledge of ETL testing and data migration validation by ensuring that migrated data maintains accuracy, completeness, consistency, and integrity between source and target systems.

---

**Project Repository:**  
https://github.com/satarla/Retail-Data-Migration-Testing
