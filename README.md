# E-commerce Intelligence Platform

An end-to-end data engineering, data analytics, and machine learning platform.

## Features

- ETL pipeline processing 541,909 historical retail records.
- Cloud PostgreSQL database hosted on Supabase.
- Interactive business analytics dashboard.
- Random Forest sales forecasting.
- Simulated incoming order ingestion.
- Automatically refreshed order monitoring.

## Technology Stack

Python, SQL, Pandas, NumPy, PostgreSQL, Supabase, Scikit-learn, SQLAlchemy, Streamlit and Git.

## Model Evaluation

- Random Forest MAE: £10,860.70
- Random Forest RMSE: £18,213.71
- Baseline MAE: £11,081.93

## Dataset

Chen, D. (2015). Online Retail. UCI Machine Learning Repository.

https://doi.org/10.24432/C5BW33

Dataset license: CC BY 4.0.

Historical records are from 2010–2011. Incoming orders are simulated for demonstration purposes.
## Live Application

https://mohan-ecommerce-intelligence.streamlit.app/

## Automated Data Ingestion

GitHub Actions is configured to generate and insert
10 simulated orders every 15 minutes into Supabase
PostgreSQL.

The Streamlit dashboard refreshes live order metrics
every 30 seconds during an active session.

Database credentials are managed through environment
variables and cloud secrets.

## Project Limitations

- Historical retail data is from 2010–2011.
- Incoming live orders are simulated.
- Sales forecasts are based on historical patterns.
- Scheduled workflow executions may be delayed.