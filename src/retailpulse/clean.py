import pandas as pd


def clean(raw):
    df = raw.rename(columns={"Customer ID":"customer_id", "Invoice":"invoice",
        "StockCode":"product", "InvoiceDate":"date", "Quantity":"quantity",
        "Description":"description", "Price":"price", "Country":"country"}).copy()
    df["date"] = pd.to_datetime(df.date, errors="coerce", format="mixed")
    for col in ["customer_id", "price", "quantity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["customer_id","invoice","product","date","quantity","price"])
    df["customer_id"] = df.customer_id.astype(int)
    for col in ["invoice", "product"]:
        df[col] = df[col].astype(str).str.strip().str.upper()
    df["country"] = df.country.fillna("Unknown").str.strip()
    df["description"] = df.description.fillna("Unknown")
    df = df[(df.price > 0) & (df.quantity != 0)].drop_duplicates().copy()
    # Keep refunds for the return-share feature, never count them as purchases.
    df["returned"] = df.invoice.str.startswith("C") | (df.quantity < 0)
    df["amount"] = (df.price * df.quantity).round(2)
    return df.sort_values("date", kind="stable").reset_index(drop=True)
