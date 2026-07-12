import pandas as pd
from surprise import Dataset, Reader, SVD
import random

# Load CSV file
df = pd.read_csv("sale_orders.csv")

# Keep only required columns
df = df[["partner_id", "product_name", "quantity"]]

# Drop missing values
df = df.dropna()

# Limit to 100,000 records
df = df.head(100000)

# Optional: aggregate duplicate customer-product purchases
# (if same customer bought same product multiple times)
df = df.groupby(
    ["partner_id", "product_name"],
    as_index=False
)["quantity"].sum()

print(f"Training on {len(df)} interactions")
print(f"Customers: {df['partner_id'].nunique()}")
print(f"Products: {df['product_name'].nunique()}")

# Define rating scale based on quantity
reader = Reader(rating_scale=(1, df["quantity"].max()))

# Load into Surprise
data = Dataset.load_from_df(
    df[["partner_id", "product_name", "quantity"]],
    reader
)

# Build training set
trainset = data.build_full_trainset()

# Train SVD model
model = SVD(n_factors=50, n_epochs=20, random_state=42)
model.fit(trainset)

# Get all users and products
all_users = df["partner_id"].unique().tolist()
all_products = df["product_name"].unique().tolist()

# Pick 3 random customers
sample_users = random.sample(all_users, 3)

recommendations = {}

for user in sample_users:
    # Products already purchased by this customer
    purchased = set(
        df[df["partner_id"] == user]["product_name"].tolist()
    )

    # Predict scores for unseen products
    predictions = []
    for product in all_products:
        if product not in purchased:
            pred = model.predict(user, product)
            predictions.append((product, pred.est))

    # Top 3 recommendations
    top_3 = sorted(
        predictions,
        key=lambda x: x[1],
        reverse=True
    )[:3]

    recommendations[user] = top_3

# Display recommendations
for user, recs in recommendations.items():
    print(f"\nRecommendations for Customer {user}:")
    for product, score in recs:
        print(f"  {product} -> predicted score: {score:.2f}")
