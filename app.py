import streamlit as st
import pandas as pd
from pathlib import Path
from sqlalchemy import text
from src.db_connection import engine

# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent

# Configure the web application
st.set_page_config(
    page_title="E-commerce Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("E-commerce Intelligence Platform")
st.caption("Data Engineering | Data Analysis | Data Science")

# Reusable database query function
@st.cache_data(ttl=60)
def query_data(sql):
    with engine.connect() as conn:
        return pd.read_sql_query(text(sql), conn)


# Refresh dashboard
if st.button("Refresh Data"):
    query_data.clear()


# ==========================================
# 1. BUSINESS KPI ANALYSIS
# ==========================================

kpi = query_data("""
    SELECT
        SUM(total_amount) AS revenue,
        COUNT(DISTINCT invoice_no) AS orders,
        COUNT(DISTINCT customer_id) AS customers,
        SUM(quantity) AS units
    FROM analytics.retail_transactions
    WHERE is_valid_sale = TRUE
""").iloc[0]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Gross Sales", f"£{kpi['revenue']/1_000_000:.2f}M")
col2.metric("Total Orders", f"{int(kpi['orders']):,}")
col3.metric("Known Customers", f"{int(kpi['customers']):,}")
col4.metric("Units Sold", f"{int(kpi['units']):,}")

st.divider()


# ==========================================
# 2. MONTHLY SALES ANALYSIS
# ==========================================

st.subheader("Monthly Sales Trend")

monthly = query_data("""
    SELECT
        DATE_TRUNC('month', invoice_date) AS month,
        SUM(total_amount) AS revenue
    FROM analytics.retail_transactions
    WHERE is_valid_sale = TRUE
    GROUP BY month
    ORDER BY month
""")

st.line_chart(monthly, x="month", y="revenue")

st.caption("December 2011 contains incomplete monthly data.")

st.divider()


# ==========================================
# 3. COUNTRY-WISE SALES ANALYSIS
# ==========================================

st.subheader("Top 10 Countries by Sales")

countries = query_data("""
    SELECT
        country,
        SUM(total_amount) AS revenue
    FROM analytics.retail_transactions
    WHERE is_valid_sale = TRUE
    GROUP BY country
    ORDER BY revenue DESC
    LIMIT 10
""")

st.bar_chart(countries, x="country", y="revenue")

st.dataframe(countries, hide_index=True)

st.divider()


# ==========================================
# 4. PRODUCT PERFORMANCE ANALYSIS
# ==========================================

st.subheader("Top 10 Products by Sales")

products = query_data("""
    SELECT
        stock_code,
        MAX(description) AS product_name,
        SUM(quantity) AS units_sold,
        SUM(total_amount) AS revenue
    FROM analytics.retail_transactions
    WHERE is_valid_sale = TRUE
    AND stock_code NOT IN ('DOT', 'POST', 'M')
    GROUP BY stock_code
    ORDER BY revenue DESC
    LIMIT 10
""")

st.dataframe(products, hide_index=True)

st.bar_chart(products, x="product_name", y="revenue")

st.divider()


# ==========================================
# 5. MACHINE LEARNING EVALUATION
# ==========================================

st.header("Sales Forecasting")

st.caption("Random Forest Regression")

# Read model evaluation results
forecast = pd.read_csv(
    BASE_DIR / "data/processed/forecast_evaluation.csv",
    parse_dates=["sale_date"]
)

# Calculate prediction errors
errors = forecast["daily_sales"] - forecast["predicted_sales"]

# Calculate evaluation metrics
mae = errors.abs().mean()
rmse = (errors.pow(2).mean()) ** 0.5

# Load ML dataset for baseline comparison
ml_data = pd.read_csv(
    BASE_DIR / "data/processed/ml_daily_sales.csv",
    parse_dates=["sale_date"]
)

# Join evaluation results with historical lag values
forecast = forecast.merge(
    ml_data[["sale_date", "lag_7"]],
    on="sale_date",
    how="left"
)

# Calculate baseline error
baseline_mae = (
    forecast["daily_sales"] - forecast["lag_7"]
).abs().mean()

# Calculate percentage error reduction
improvement = (
    (baseline_mae - mae) / baseline_mae
) * 100

# Display ML evaluation metrics
m1, m2, m3, m4 = st.columns(4)

m1.metric("Model MAE", f"£{mae:,.2f}")
m2.metric("Model RMSE", f"£{rmse:,.2f}")
m3.metric("Baseline MAE", f"£{baseline_mae:,.2f}")
m4.metric("MAE Reduction", f"{improvement:.2f}%")

# Compare actual and predicted sales
st.subheader("Actual vs Predicted Sales")

chart_data = forecast.set_index("sale_date")[
    ["daily_sales", "predicted_sales"]
].rename(columns={
    "daily_sales": "Actual Sales",
    "predicted_sales": "Predicted Sales"
})

st.line_chart(chart_data)

# Display prediction results
st.dataframe(
    forecast[["sale_date", "daily_sales", "predicted_sales"]],
    hide_index=True
)

st.caption(
    "Model evaluated on 28 historical test days. "
    "These results are not live future predictions."
)
import joblib

st.divider()
st.header("Interactive Sales Prediction")

# Load the previously trained ML model
model = joblib.load(
    BASE_DIR / "models/sales_forecast.joblib"
)

# Default values from historical sales
latest = ml_data.sort_values("sale_date")

# Collect prediction inputs from the user
with st.form("prediction_form"):

    forecast_date = st.date_input(
        "Forecast Date",
        value=latest["sale_date"].max().date()
        + pd.Timedelta(days=1)
    )

    lag_1 = st.number_input(
        "Previous Day Sales (£)",
        min_value=0.0,
        value=float(latest["daily_sales"].iloc[-1])
    )

    lag_7 = st.number_input(
        "Sales Seven Days Ago (£)",
        min_value=0.0,
        value=float(latest["daily_sales"].iloc[-7])
    )

    rolling_mean = st.number_input(
        "Previous 7-Day Average Sales (£)",
        min_value=0.0,
        value=float(latest["daily_sales"].tail(7).mean())
    )

    predict = st.form_submit_button("Predict Sales")

# Generate prediction
if predict:

    # Convert user inputs into model features
    input_data = pd.DataFrame({
        "day_of_week": [forecast_date.weekday()],
        "lag_1": [lag_1],
        "lag_7": [lag_7],
        "rolling_mean_7": [rolling_mean]
    })

    # Perform model inference
    prediction = model.predict(input_data)[0]

    # Display prediction
    st.success(f"Predicted Daily Sales: £{prediction:,.2f}")

st.caption(
    "Scenario prediction based on a model trained "
    "using historical retail data."
)
st.divider()
st.header("Live Order Monitoring")
st.caption("Simulated order events | Auto-refresh every 30 seconds")

# Refresh only this section every 30 seconds
@st.fragment(run_every="30s")
def live_dashboard():

    # Retrieve the latest database information
    with engine.connect() as conn:

        # Calculate live business metrics
        live_kpi = pd.read_sql_query(text("""
            SELECT
                COUNT(*) AS total_orders,
                COALESCE(SUM(total_amount), 0) AS total_sales,
                COALESCE(SUM(quantity), 0) AS total_units
            FROM analytics.live_orders
        """), conn).iloc[0]

        # Retrieve the most recent 20 orders
        live_orders = pd.read_sql_query(text("""
            SELECT
                created_at,
                product_name,
                quantity,
                unit_price,
                total_amount
            FROM analytics.live_orders
            ORDER BY created_at DESC
            LIMIT 20
        """), conn)

    # Display live metrics
    c1, c2, c3 = st.columns(3)

    c1.metric("Live Orders", int(live_kpi["total_orders"]))

    c2.metric(
        "Live Sales",
        f"£{live_kpi['total_sales']:,.2f}"
    )

    c3.metric("Live Units Sold", int(live_kpi["total_units"]))

    # Display recent orders
    st.subheader("Latest Incoming Orders")
    st.dataframe(live_orders, hide_index=True)

    st.caption(
        f"Last refreshed: {pd.Timestamp.now(tz='UTC')}"
    )

# Execute the live dashboard
live_dashboard()