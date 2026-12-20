import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

# Locate and load the environment configuration
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True, interpolate=False)

# Construct the PostgreSQL connection URL
url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

# Create the database engine with encrypted connectivity
engine = create_engine(
    url,
    connect_args={"sslmode": "require"}
)

# Test the connection
if __name__ == "__main__":
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("Database connection successful:", result.scalar())