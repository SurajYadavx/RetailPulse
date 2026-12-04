# SQL practice

The Python build creates a fresh SQLite file, enables foreign keys, loads the four
tables and runs scripts 03 through 06. Open data/processed/retail.db to inspect it.
Use the saved customer_summary.csv to compare SQL with pandas.

For MySQL 8, select an empty practice database and run 01. Export the four
SQLite tables as CSV with DB Browser for SQLite. Import customers and products
first, then invoices and invoice_lines. Use the MySQL import wizard and match
headers. Run 03 through 06 in order. MySQL provides DATEDIFF directly.
Import the five matching fields from the ranked CSV into churn_scores.
The CRUD example uses a reserved demonstration ID.
