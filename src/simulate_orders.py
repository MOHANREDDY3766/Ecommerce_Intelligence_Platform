import random
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import text
from db_connection import engine

# Sample products with simulated prices
products = [
    ("22423", "Regency Cakestand", Decimal("12.75")),
    ("47566", "Party Bunting", Decimal("4.95")),
    ("23084", "Rabbit Night Light", Decimal("2.08")),
    ("85099B", "Jumbo Bag", Decimal("2.08"))
]

# Generate simulated orders
orders = []

for i in range(10):

    # Randomly select a product
    stock_code, product_name, price = random.choice(products)

    # Generate a random quantity
    quantity = random.randint(1, 10)

    # Validate the transaction
    if quantity <= 0 or price <= 0:
        raise ValueError("Invalid order")

    # Transform transaction data
    order = {
        "order_id": str(uuid.uuid4()),
        "stock_code": stock_code,
        "product_name": product_name,
        "quantity": quantity,
        "unit_price": price,
        "total_amount": quantity * price,
        "created_at": datetime.now(timezone.utc)
    }

    orders.append(order)

# Start a database transaction
with engine.begin() as conn:

    # Create a separate table for simulated orders
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS analytics.live_orders (
            order_id UUID PRIMARY KEY,
            stock_code TEXT NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER CHECK (quantity > 0),
            unit_price NUMERIC(12,2) CHECK (unit_price > 0),
            total_amount NUMERIC(14,2),
            created_at TIMESTAMPTZ NOT NULL
        );
    """))

    # Load newly generated orders
    conn.execute(text("""
        INSERT INTO analytics.live_orders (
            order_id, stock_code, product_name,
            quantity, unit_price, total_amount, created_at
        )
        VALUES (
            :order_id, :stock_code, :product_name,
            :quantity, :unit_price, :total_amount, :created_at
        )
    """), orders)

print("10 new simulated orders inserted successfully!")