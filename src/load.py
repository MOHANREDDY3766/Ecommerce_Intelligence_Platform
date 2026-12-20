from pathlib import Path
from db_connection import engine

# Locate the processed dataset
BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "data/processed/cleaned_retail.csv"

# Establish database connection
conn = engine.raw_connection()

try:
    with conn.cursor() as cursor:

        # Create a schema to organize our database tables
        cursor.execute("""
            CREATE SCHEMA IF NOT EXISTS analytics;
        """)

        # Create the table and define column data types
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analytics.retail_transactions (
                id BIGSERIAL PRIMARY KEY,
                invoice_no TEXT,
                stock_code TEXT,
                description TEXT,
                quantity INTEGER,
                invoice_date TIMESTAMP,
                unit_price NUMERIC(18,4),
                customer_id BIGINT,
                country TEXT,
                is_duplicate BOOLEAN,
                is_cancelled BOOLEAN,
                is_potential_return BOOLEAN,
                is_non_positive_price BOOLEAN,
                is_valid_sale BOOLEAN,
                total_amount NUMERIC(18,4)
            );
        """)

        # Prevent another writer from interfering with initial loading
        cursor.execute("""
            LOCK TABLE analytics.retail_transactions
            IN SHARE ROW EXCLUSIVE MODE;
        """)

        # Check whether data is already loaded
        cursor.execute("""
            SELECT COUNT(*) FROM analytics.retail_transactions;
        """)
        count = cursor.fetchone()[0]

        if count == 0:

            # Efficient bulk loading using PostgreSQL COPY
            with open(file_path, "r", encoding="utf-8", newline="") as file:
                cursor.copy_expert("""
                    COPY analytics.retail_transactions (
                        invoice_no, stock_code, description,
                        quantity, invoice_date, unit_price,
                        customer_id, country, is_duplicate,
                        is_cancelled, is_potential_return,
                        is_non_positive_price, is_valid_sale,
                        total_amount
                    )
                    FROM STDIN WITH (FORMAT CSV, HEADER TRUE)
                """, file)

            print("Data loaded successfully!")

        else:
            print("Table already contains data. Skipping load.")

        # Verify the loaded record count
        cursor.execute("""
            SELECT COUNT(*) FROM analytics.retail_transactions;
        """)
        total = cursor.fetchone()[0]

        if total != 541909:
            raise ValueError(f"Unexpected record count: {total}")

        print("Total database records:", total)

    # Permanently save the transaction
    conn.commit()

except Exception:
    # Undo changes if loading fails
    conn.rollback()
    raise

finally:
    # Release the database connection
    conn.close()