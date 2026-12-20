import pandas as pd
import numpy as np
from pathlib import Path

# Locate the processed dataset
BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "data/processed/cleaned_retail.csv"

# Read processed data
df = pd.read_csv(file_path, dtype={
    "InvoiceNo": str,
    "StockCode": str,
    "CustomerID": "Int64"
})

# Check whether all original records are preserved
assert len(df) == 541909, "Unexpected record count"

# Check for missing product descriptions
assert df["Description"].notna().all(), "Missing descriptions"

# Verify transaction amount calculations
expected = df["Quantity"] * df["UnitPrice"]

assert np.allclose(
    df["TotalAmount"], expected
), "Incorrect transaction amounts"

# Select valid regular sales
sales = df[df["IsValidSale"] == True]

# Ensure valid sales contain positive values
assert (sales["Quantity"] > 0).all(), "Invalid quantity"
assert (sales["UnitPrice"] > 0).all(), "Invalid price"

# Ensure flagged cancellations and duplicates are excluded
assert not sales["IsCancelled"].any(), "Cancellation detected"
assert not sales["IsDuplicate"].any(), "Duplicate detected"

print("All data validation checks passed!")
print("Total records:", len(df))
print("Valid sales records:", len(sales))
print("Gross sales (GBP):", round(sales["TotalAmount"].sum(), 2))