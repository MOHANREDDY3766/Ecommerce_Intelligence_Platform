import pandas as pd
from pathlib import Path

# Locate the project's root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define the raw dataset path
file_path = BASE_DIR / "data" / "raw" / "Online Retail.xlsx"

# Extract data from the Excel file
df = pd.read_excel(file_path)

# Display the first 5 records
print(df.head())

# Display the number of rows and columns
print("Dataset shape:", df.shape)

# Display column names
print("Columns:", df.columns.tolist())

# Inspect data types and missing values
df.info()

print("\nMissing values:")
print(df.isnull().sum())
# Check duplicate records
print("\nDuplicate records:", df.duplicated().sum())

# Check negative quantities (potential returns)
print("Negative quantities:", (df["Quantity"] < 0).sum())

# Check zero quantities
print("Zero quantities:", (df["Quantity"] == 0).sum())

# Check invalid or zero prices
print("Non-positive prices:", (df["UnitPrice"] <= 0).sum())

# Identify cancelled invoices
cancelled = df["InvoiceNo"].astype(str).str.upper().str.startswith("C")
print("Cancellation records:", cancelled.sum())

# Count unique customers and products
print("Unique customers:", df["CustomerID"].nunique())
print("Unique products:", df["StockCode"].nunique())