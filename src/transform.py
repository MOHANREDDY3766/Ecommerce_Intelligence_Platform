import pandas as pd
from pathlib import Path

# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define input and output paths
input_path = BASE_DIR / "data/raw/Online Retail.xlsx"
output_path = BASE_DIR / "data/processed/cleaned_retail.csv"

# Read the original dataset
df = pd.read_excel(input_path)

print("Original records:", len(df))

# Flag exact duplicate rows before modifying data
df["IsDuplicate"] = df.duplicated()

# Replace missing product descriptions
df["Description"] = df["Description"].fillna("Unknown Product")

# Convert customer IDs without losing missing values
df["CustomerID"] = df["CustomerID"].astype("Int64")

# Convert invoice and product identifiers to strings
df["InvoiceNo"] = df["InvoiceNo"].astype(str)
df["StockCode"] = df["StockCode"].astype(str)

# Identify cancelled invoices
df["IsCancelled"] = df["InvoiceNo"].str.upper().str.startswith("C")

# Identify negative quantities
df["IsPotentialReturn"] = df["Quantity"] < 0

# Identify zero or negative prices
df["IsNonPositivePrice"] = df["UnitPrice"] <= 0

# Identify valid regular sales
df["IsValidSale"] = (
    (df["Quantity"] > 0)
    & (df["UnitPrice"] > 0)
    & (~df["IsCancelled"])
    & (~df["IsDuplicate"])
)

# Calculate transaction amount in British pounds
df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

# Save processed data without saving the row index
df.to_csv(output_path, index=False)

# Display results
print("Processed records:", len(df))
print("Valid sales records:", df["IsValidSale"].sum())
print("File saved:", output_path)