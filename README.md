
# Retail Data Migration Testing Project

## Project Overview
An end-to-end retail data migration validation project using PostgreSQL, Python, Databricks, and Power BI.

## Technologies Used
- PostgreSQL
- Python
- Pandas
- Databricks
- SQL
- Power BI
- Git and GitHub
- Excel

## Source Tables
- Customers
- Products
- Orders
- Order Items

## Target Tables
- bronze_customers
- bronze_products
- bronze_orders
- bronze_order_items

## Testing Activities
1. Source-to-target data validation
2. Schema validation
3. Primary key validation
4. NULL value validation
5. Referential integrity validation
6. Data type validation
7. Consolidated test reporting

## Latest Validation Results

| Test | Passed | Failed |
|---|---:|---:|
| Source-to-target | 57 | 0 |
| Primary key | 24 | 0 |
| NULL validation | 36 | 0 |
| Referential integrity | 6 | 0 |
| Data type | 18 | 0 |
| Total | 141 | 0 |

## Final Report
reports/final_migration_testing_report.xlsx

## Project Objective
To validate data completeness, consistency, accuracy,
and integrity during migration from PostgreSQL source
CSV snapshots to Databricks target CSV snapshots.
