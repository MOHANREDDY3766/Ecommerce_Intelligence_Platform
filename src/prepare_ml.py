import pandas as pd
from pathlib import Path
from sqlalchemy import text
from db_connection import engine

BASE_DIR = Path(__file__).resolve().parent.parent

# Retrieve historical daily sales
query = """
SELECT
    DATE_TRUNC('day', invoice_date) AS sale_date,
    SUM(total_amount) AS daily_sales
FROM analytics.retail_transactions
WHERE is_valid_sale = TRUE
AND invoice_date < '2011-12-09'
GROUP BY sale_date
ORDER BY sale_date
"""

with engine.connect() as conn:
    df = pd.read_sql_query(text(query), conn)

# Convert dates into datetime format
df["sale_date"] = pd.to_datetime(df["sale_date"])

# Create a continuous daily timeline
df = df.set_index("sale_date").asfreq("D")

# Assume missing transaction days represent zero sales
df["daily_sales"] = df["daily_sales"].fillna(0)

# Feature engineering
df["day_of_week"] = df.index.day_of_week
df["lag_1"] = df["daily_sales"].shift(1)
df["lag_7"] = df["daily_sales"].shift(7)

# Calculate average sales over the previous 7 days
df["rolling_mean_7"] = (
    df["daily_sales"].shift(1).rolling(7).mean()
)

# Remove rows without enough historical information
df = df.dropna()

# Save the ML-ready dataset
output_path = BASE_DIR / "data/processed/ml_daily_sales.csv"
df.to_csv(output_path)

print(df.head(10))
print("ML dataset shape:", df.shape)