import random
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import text
from db_connection import engine

# Sample products
products = [
    ("22423", "Regency Cakestand", Decimal("12.75")),
    ("47566", "Party Bunting", Decimal("4.95")),
    ("23084", "Rabbit Night Light", Decimal("2.08")),
    ("85099B", "Jumbo Bag", Decimal("2.08"))
]

# Generate new orders
orders = []

for i in range(10):

    stock_code, product_name, price = random.choice(products)

    quantity = random.randint(1, 10)

    if quantity <= 0 or price <= 0:
        raise ValueError("Invalid order")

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

# Insert orders into the existing database table
with engine.begin() as conn:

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