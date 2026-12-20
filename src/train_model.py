import pandas as pd
import numpy as np
import joblib
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

BASE_DIR = Path(__file__).resolve().parent.parent

# Load ML-ready dataset
df = pd.read_csv(
    BASE_DIR / "data/processed/ml_daily_sales.csv",
    parse_dates=["sale_date"]
)

df = df.sort_values("sale_date")

# Input features
X = df[[
    "day_of_week",
    "lag_1",
    "lag_7",
    "rolling_mean_7"
]]

# Target variable
y = df["daily_sales"]

# Chronological train-test split
X_train = X.iloc[:-28]
X_test = X.iloc[-28:]

y_train = y.iloc[:-28]
y_test = y.iloc[-28:]

# Create the Random Forest model
model = RandomForestRegressor(
    n_estimators=200,
    min_samples_leaf=3,
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

# Predict sales for the testing period
predictions = model.predict(X_test)

# Evaluate the model
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))

# Compare against a simple baseline:
# Predict the same sales as seven days ago
baseline_mae = mean_absolute_error(
    y_test, X_test["lag_7"]
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Random Forest MAE:", round(mae, 2))
print("Random Forest RMSE:", round(rmse, 2))
print("Baseline MAE:", round(baseline_mae, 2))

# Save evaluation results
results = df[["sale_date", "daily_sales"]].iloc[-28:].copy()
results["predicted_sales"] = predictions

results.to_csv(
    BASE_DIR / "data/processed/forecast_evaluation.csv",
    index=False
)

# Save trained model
joblib.dump(
    model,
    BASE_DIR / "models/sales_forecast.joblib"
)

print("Model saved successfully!")
