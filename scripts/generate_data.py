"""
Generate synthetic datasets for Product Manufacturing Analytics Project
Raw files: raw_materials.csv, suppliers.csv, products.csv,
production_orders.csv, shipments.csv
Location: data/raw/
"""

import os
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta

# Output directory
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
OUT_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(OUT_DIR, exist_ok=True)

# fake = Faker(["en_IN", "hi_IN"])
fake = Faker("en_IN")
np.random.seed(42)

RECORDS = 60000
SUPPLIERS_N = 200
PRODUCTS_N = 200

# -----------------------
# Suppliers
# -----------------------
suppliers = []
for i in range(1, SUPPLIERS_N + 1):
    suppliers.append({
        "supplier_id": i,
        "supplier_name": fake.company(),
        "location": f"{fake.city()}, {fake.state()}",
        "rating": round(np.clip(np.random.normal(4.0, 0.5), 1.0, 5.0), 2)
    })

suppliers_df = pd.DataFrame(suppliers)
suppliers_df.to_csv(os.path.join(OUT_DIR, "suppliers.csv"), index=False)

# -----------------------
# Raw Materials
# -----------------------
materials_list = [
    ("Steel Rod", "Metals"), ("Plastic Resin", "Polymers"),
    ("Aluminium Sheet", "Metals"), ("Lithium Cell", "Electronics"),
    ("Glass Panel", "Glass & Ceramics"), ("Copper Wire", "Metals"),
    ("Rubber Gasket", "Polymers"), ("Silicon Chip", "Electronics")
]

raw_materials = []
for i, (name, cat) in enumerate(materials_list, 1):
    raw_materials.append({
        "material_id": i,
        "material_name": name,
        "category": cat,
        "cost_per_unit": round(np.random.uniform(20, 500), 2),
        "supplier_id": np.random.randint(1, SUPPLIERS_N + 1)
    })

pd.DataFrame(raw_materials).to_csv(os.path.join(OUT_DIR, "raw_materials.csv"), index=False)

# -----------------------
# Products
# -----------------------
product_names = [
    ("Electric Scooter", "Automotive"),
    ("Smartwatch", "Electronics"),
    ("Solar Panel", "Energy"),
    ("Laptop", "Electronics"),
    ("Water Purifier", "Home Appliance"),
    ("EV Battery Pack", "Automotive"),
    ("Mobile Phone", "Electronics"),
    ("LED Bulb", "Energy")
]

products = []
for i, (name, cat) in enumerate(product_names, 1):
    cost = round(np.random.uniform(200, 1000), 2)
    price = round(cost * np.random.uniform(1.2, 1.8), 2)
    products.append({
        "product_id": i,
        "product_name": name,
        "category": cat,
        "unit_cost": cost,
        "unit_price": price
    })

pd.DataFrame(products).to_csv(os.path.join(OUT_DIR, "products.csv"), index=False)

# -----------------------
# Production Orders
# -----------------------
prod_orders = []
start_date = datetime(2024, 1, 1)

for i in range(1, RECORDS + 1):
    product_id = np.random.randint(1, len(product_names) + 1)
    material_id = np.random.randint(1, len(materials_list) + 1)
    quantity = np.random.randint(50, 500)
    prod_date = start_date + timedelta(days=np.random.randint(0, 365))
    status = np.random.choice(["Completed", "In-Progress", "Pending"], p=[0.6, 0.3, 0.1])

    prod_orders.append({
        "order_id": i,
        "product_id": product_id,
        "material_id": material_id,
        "quantity": quantity,
        "production_date": prod_date.strftime("%Y-%m-%d"),
        "status": status
    })

prod_orders_df = pd.DataFrame(prod_orders)
prod_orders_df.to_csv(os.path.join(OUT_DIR, "production_orders.csv"), index=False)

# -----------------------
# Shipments
# -----------------------
destinations = [
    "Mumbai, Maharashtra", "Delhi, NCR", "Bengaluru, Karnataka",
    "Hyderabad, Telangana", "Chennai, Tamil Nadu",
    "Kolkata, West Bengal", "Pune, Maharashtra", "Ahmedabad, Gujarat"
]

shipments = []
for i in range(1, RECORDS + 1):
    order_id = i
    product_id = prod_orders_df.loc[i-1, "product_id"]
    qty = prod_orders_df.loc[i-1, "quantity"]
    qty_shipped = max(0, qty - np.random.randint(0, 20))
    ship_date = datetime.strptime(
        prod_orders_df.loc[i-1, "production_date"], "%Y-%m-%d"
    ) + timedelta(days=np.random.randint(5, 20))
    destination = np.random.choice(destinations)
    destination=destination.split(',')[0]
    # print(destination)
    # break
    # print(destination)
    shipments.append({
        "shipment_id": i,
        "order_id": order_id,
        "product_id": product_id,
        "quantity_shipped": qty_shipped,
        "shipment_date": ship_date.strftime("%Y-%m-%d"),
        "destination": destination
    })

pd.DataFrame(shipments).to_csv(os.path.join(OUT_DIR, "shipments.csv"), index=False)

print("✅ Synthetic datasets generated in data/raw/")
