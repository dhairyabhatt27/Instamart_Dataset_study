import pandas as pd

# Paths to your original CSVs
prior_csv = r"data/order_products__prior.csv"
train_csv = r"data/order_products__train.csv"

# Read both CSVs
prior_df = pd.read_csv(prior_csv)
train_df = pd.read_csv(train_csv)

# Concatenate the two DataFrames
merged_df = pd.concat([prior_df, train_df], ignore_index=True)

# Optional: check shape
print("Merged DataFrame shape:", merged_df.shape)

# Save to a new CSV
merged_csv = "data/order_products.csv"
merged_df.to_csv(merged_csv, index=False)

print(f"Merged CSV saved as {merged_csv}")
