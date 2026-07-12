import pandas as pd

orders = pd.read_csv("sale_orders_fixed.csv")

# FORCE numeric (critical)
orders["partner_id"] = pd.to_numeric(orders["partner_id"], errors="coerce")

# DEBUG
print("NaN partner_id:", orders["partner_id"].isna().sum())

# DROP INVALID ROWS
orders = orders.dropna(subset=["partner_id"])

# CAST INT (Odoo requirement)
orders["partner_id"] = orders["partner_id"].astype(int)

print("Final valid orders:", len(orders))
