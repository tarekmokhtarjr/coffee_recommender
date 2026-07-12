import random
from faker import Faker
import pandas as pd

fake = Faker("de_DE")

# ==========================================================
# CONFIGURATION
# ==========================================================

NUM_CUSTOMERS = 500
NUM_ORDERS = 100000

# ==========================================================
# PRODUCT CATEGORIES
# ==========================================================

product_categories = {
    "Single Origin": [
        "Privat Kaffee African Blue",
        "Privat Kaffee Brazil Mild",
        "Privat Kaffee Colombia Fino",
        "Privat Kaffee Guatemala Grande",
        "Privat Kaffee Ethiopia Aroma",
        "Privat Kaffee Kenya Highlands",
        "Privat Kaffee Sumatra Reserve",
        "Privat Kaffee Peru Organic",
        "Privat Kaffee Costa Rica Tarrazu",
        "Privat Kaffee Panama Select",
    ],
    "Espresso": [
        "Espresso Milano",
        "Espresso Roma",
        "Espresso Napoli",
        "Espresso Sicilia",
        "Espresso Barista Classic",
        "Espresso Barista Intense",
        "Espresso Crema",
        "Espresso Supremo",
        "Espresso Dark Roast",
        "Espresso Premium Blend",
    ],
    "Filter Coffee": [
        "Feine Milde",
        "Mild Filter Gold",
        "Breakfast Coffee",
        "Morning Blend",
        "Classic Filter Roast",
        "German House Blend",
        "Nordic Light Roast",
        "Traditional Roast",
        "Family Blend",
        "Premium Filter Selection",
    ],
    "Capsules": [
        "Cafissimo Classico Capsule",
        "Cafissimo Espresso Capsule",
        "Cafissimo Intense Capsule",
        "Cafissimo Colombia Capsule",
        "Cafissimo Brazil Capsule",
        "Cafissimo Ethiopia Capsule",
        "Cafissimo Caffe Crema Capsule",
        "Cafissimo Decaf Capsule",
        "Cafissimo Vanilla Capsule",
        "Cafissimo Caramel Capsule",
    ],
    "Decaf": [
        "Swiss Water Decaf",
        "Decaf Espresso",
        "Decaf Crema",
        "Organic Decaf Blend",
        "Premium Decaf Selection",
    ],
    "Seasonal & Flavored": [
        "Winter Blend",
        "Christmas Roast",
        "Cinnamon Arabica",
        "Hazelnut Arabica",
        "Vanilla Arabica",
        "Caramel Roast",
        "Chocolate Mocha Blend",
        "Pumpkin Spice Coffee",
        "Gingerbread Roast",
    ],
    "Premium Blends": [
        "Barista House Blend",
        "Organic Fairtrade Blend",
        "Premium Crema Gold",
        "Roasters Choice",
        "Signature Arabica Blend",
        "Limited Edition Estate Coffee",
    ]
}

# ==========================================================
# FLATTEN PRODUCTS
# ==========================================================

products = []

for category, items in product_categories.items():
    for item in items:
        products.append(item)

# ==========================================================
# PRODUCT CATEGORY CSV
# ==========================================================

categories = []

for idx, category in enumerate(product_categories.keys(), start=1):
    categories.append({
        "category_id": idx,
        "category_name": category
    })

categories_df = pd.DataFrame(categories)

# ==========================================================
# PRODUCT CSV
# ==========================================================

product_rows = []

product_id = 1

for category, items in product_categories.items():

    for product in items:

        product_rows.append({
            "product_id": product_id,
            "product_name": product,
            "category_name": category,
            "sales_price": round(random.uniform(5.99, 14.99), 2)
        })

        product_id += 1

products_df = pd.DataFrame(product_rows)

# ==========================================================
# CUSTOMER GENERATION
# ==========================================================

customers = []
mobile_prefixes = [
    "151",
    "152",
    "155",
    "157",
    "159",
    "160",
    "162",
    "163",
    "170",
    "171",
    "172",
    "173",
    "174",
    "175",
    "176",
    "177",
    "178",
    "179"
]
for customer_id in range(1, NUM_CUSTOMERS + 1):

    first_name = fake.first_name().title()
    last_name = fake.last_name().title()
    phone = "+49" + random.choice(mobile_prefixes) + str(random.randint(1000000, 9999999))
    customers.append({
        "customer_id": customer_id,
        "external_id": f"partner_{customer_id}",
        "first_name": first_name,
        "last_name": last_name,
        "name": f"{first_name} {last_name}",
        "email": fake.unique.email(),
        "phone": phone,
        "street": fake.street_address(),
        "city": fake.city(),
        "zip": fake.postcode(),
        "country": "Germany"
    })
customers_df = pd.DataFrame(customers)

# ==========================================================
# USER ACCOUNTS
# ==========================================================

users = []

for c in customers:

    username = (
        f"{c['first_name']}.{c['last_name']}"
        .lower()
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("ß", "ss")
        .replace(" ", "")
    )

    users.append({
        "user_id": c["customer_id"],

        # Odoo relation
        "partner_external_id": c["external_id"],

        # identical data
        "customer_id": c["customer_id"],
        "name": c["name"],
        "email": c["email"],
        "login": c["email"],
        "phone": c["phone"],

        "username": username,

        "password": fake.password(
            length=12,
            special_chars=True,
            digits=True,
            upper_case=True,
            lower_case=True
        )
    })

users_df = pd.DataFrame(users)

# ==========================================================
# CUSTOMER PREFERENCES
# ==========================================================

customer_preferences = {}

for customer_id in range(1, NUM_CUSTOMERS + 1):

    favorite_products = random.sample(products, 8)

    customer_preferences[customer_id] = favorite_products

# ==========================================================
# ORDER GENERATION
# ==========================================================

orders = []

for order_id in range(1, NUM_ORDERS + 1):

    customer_id = random.randint(1, NUM_CUSTOMERS)

    favorites = customer_preferences[customer_id]

    # 70% chance customer buys a favorite product
    if random.random() < 0.70:
        product = random.choice(favorites)
    else:
        product = random.choice(products)

    quantity = random.randint(1, 5)

    price = round(random.uniform(5.99, 14.99), 2)

    order_date = fake.date_time_between(
        start_date="-2y",
        end_date="now"
    )

    orders.append({
        "order_id": order_id,
        "customer_id": customer_id,
        "product_name": product,
        "quantity": quantity,
        "unit_price": price,
        "total_amount": round(quantity * price, 2),
        "order_date": order_date
    })

    if order_id % 10000 == 0:
        print(f"{order_id:,} orders generated")

orders_df = pd.DataFrame(orders)

# ==========================================================
# EXPORT FILES
# ==========================================================

categories_df.to_csv(
    "product_categories.csv",
    index=False
)

products_df.to_csv(
    "products.csv",
    index=False
)

customers_df.to_csv(
    "contacts.csv",
    index=False
)

users_df.to_csv(
    "user_accounts.csv",
    index=False
)

orders_df.to_csv(
    "sale_orders.csv",
    index=False
)

# ==========================================================
# SUMMARY
# ==========================================================

print()
print("=" * 50)
print("DATA GENERATION FINISHED")
print("=" * 50)

print(f"Categories : {len(categories_df):,}")
print(f"Products   : {len(products_df):,}")
print(f"Customers  : {len(customers_df):,}")
print(f"Users      : {len(users_df):,}")
print(f"Orders     : {len(orders_df):,}")

print()
print("Generated files:")
print("- product_categories.csv")
print("- products.csv")
print("- customers.csv")
print("- user_accounts.csv")
print("- sale_orders.csv")
