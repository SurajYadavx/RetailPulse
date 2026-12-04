"""Load the four normalized tables and run the course SQL exercises."""
from datetime import date
import pandas as pd
from sqlalchemy import create_engine
from . import DATA, ROOT


def build_db(lines):
    path = DATA / "retail.db"
    path.unlink(missing_ok=True)
    engine = create_engine("sqlite:///" + path.as_posix())
    sql = ROOT / "sql"
    with engine.begin() as db:
        conn = db.connection.driver_connection
        conn.create_function("DATEDIFF", 2, lambda a,b: (date.fromisoformat(a)-date.fromisoformat(b)).days)
        conn.execute("PRAGMA foreign_keys=ON")
        conn.executescript((sql / "01_schema.sql").read_text())
        tables = {
            "customers": lines[["customer_id","country"]].drop_duplicates("customer_id"),
            "products": lines[["product","description"]].drop_duplicates("product"),
            "invoices": lines[["invoice","customer_id","date","returned"]].drop_duplicates("invoice").rename(
                columns={"date":"invoice_date","returned":"cancelled"}),
            "invoice_lines": lines[["invoice","product","quantity","price"]].rename_axis("line_id").reset_index()
        }
        tables["invoices"]["invoice_date"] = tables["invoices"].invoice_date.dt.date
        for name, frame in tables.items():
            frame.to_sql(name, db, index=False, if_exists="append", chunksize=10000)
        for script in sorted(sql.glob("0[3-6]*.sql")):
            for statement in script.read_text().split(";"):
                if statement.strip():
                    result = db.exec_driver_sql(statement)
                    if result.returns_rows:
                        rows = pd.DataFrame(result.fetchall(), columns=result.keys())
                        if "recency" in rows:
                            rows.to_csv(DATA / "customer_summary.csv", index=False)
    return engine
