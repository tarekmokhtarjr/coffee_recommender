import pandas as pd
import random
from datetime import datetime, timedelta

# Load products and customers
products = pd.read_csv("products.csv")
customers = pd.read_csv("user_accounts.csv")

# Expected columns:
# products: product_id, sales_price
# customers: customer_id

product_ids = products["product_id"].tolist()
customer_ids = customers["customer_id"].tolist()

# Product prices lookup
price_lookup = dict(
    zip(products["product_id"], products["sales_price"])
)
name_lookup = dict(
    zip(products["product_id"], products["name"])
)
sale_order_lines = []

# Date range
start_date = datetime(2026, 1, 1)
end_date = datetime(2026, 5, 31)

date_range_days = (end_date - start_date).days

# Delivery product ID in Odoo
# Create this product first in Odoo (Delivery Service)
DELIVERY_PRODUCT_ID = 9999
DELIVERY_PRICE = 60

for order_id in range(1, 11):

    customer_id = random.choice(customer_ids)

    random_days = random.randint(0, date_range_days)
    order_date = start_date + timedelta(days=random_days)

    sale_name = f"SO{order_id:06d}"

    # 2–5 normal product lines
    num_lines = random.randint(2, 5)

    selected_products = random.sample(
        product_ids,
        num_lines
    )

    for product_id in selected_products:

        quantity = random.randint(1, 4)
        unit_price = price_lookup[product_id]
        product_name = name_lookup[product_id]
        sale_order_lines.append({
            "name": sale_name,
            "partner_id/id": customer_id,
            "state": "sale",
            "date_order": order_date.strftime("%Y-%m-%d %H:%M:%S"),
            "order_line/name": product_name,
            "order_line/product_id/id": product_id,
            "order_line/product_uom_qty": quantity,
            "order_line/price_unit": unit_price,
            "order_line/tax_id/name": "19% VAT"
        })

    # Add delivery line
    sale_order_lines.append({
        "name": sale_name,
        "partner_id/id": customer_id,
        "state": "sale",
        "date_order": order_date.strftime("%Y-%m-%d %H:%M:%S"),
        "order_line/name": "Delivery",
        "order_line/product_id/id": DELIVERY_PRODUCT_ID,
        "order_line/product_uom_qty": 1,
        "order_line/price_unit": DELIVERY_PRICE,
        "order_line/tax_id/name": "19% VAT"
    })

# Export
df = pd.DataFrame(sale_order_lines)

df.to_csv(
    "sale_orders_100k_multi_lines.csv",
    index=False
)

print("Generated sale_orders_100k_multi_lines.csv")
print(f"Total lines: {len(df)}")
