# --------------------------------------------------------------
# etl_pipeline.py – Extract → Transform → Staging → Load into Oracle
# --------------------------------------------------------------

import os
import pandas as pd
import logging
from sqlalchemy import create_engine
from dotenv import load_dotenv

# --------------------------------------------------------------
# Setup Logging
# --------------------------------------------------------------
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, "etl_pipeline.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()  # also print to console
    ]
)
logger = logging.getLogger(__name__)

# --------------------------------------------------------------
# Setup Paths
# --------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
STAGING_DIR = os.path.join(BASE_DIR, "data", "staging")
os.makedirs(STAGING_DIR, exist_ok=True)

# Load DB creds
load_dotenv(os.path.join(BASE_DIR, ".env"))

DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_SERVICE = os.getenv("DB_SERVICE")

oracle_conn_str = f"oracle+oracledb://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/?service_name={DB_SERVICE}"
engine = create_engine(oracle_conn_str)

# --------------------------------------------------------------
# 1. Extract (Read Raw CSVs)
# --------------------------------------------------------------
logger.info("Extracting raw data...")
suppliers = pd.read_csv(os.path.join(RAW_DIR, "suppliers.csv"))
materials = pd.read_csv(os.path.join(RAW_DIR, "raw_materials.csv"))
products = pd.read_csv(os.path.join(RAW_DIR, "products.csv"))
orders = pd.read_csv(os.path.join(RAW_DIR, "production_orders.csv"))
shipments = pd.read_csv(os.path.join(RAW_DIR, "shipments.csv"))

# --------------------------------------------------------------
# 2. Transform (Business Rules from BRD)
# --------------------------------------------------------------
logger.info("Transforming data...")

# Suppliers
suppliers["supplier_name"] = suppliers["supplier_name"].fillna("Unknown Supplier").str.title()
suppliers["location"] = suppliers["location"].fillna("Unknown")

# Materials
materials["category"] = materials["category"].fillna("General").str.title()
materials["cost_per_unit"] = materials["cost_per_unit"].fillna(0)

# Products
products["unit_cost"] = products["unit_cost"].fillna(0)
products["unit_price"] = products["unit_price"].fillna(products["unit_cost"] * 1.2)
products["profit"] = products["unit_price"] - products["unit_cost"]

# Production Orders
orders["production_date"] = pd.to_datetime(orders["production_date"])
# orders["total_cost"] = orders["quantity"] * orders["material_id"].map(
#     dict(zip(materials["material_id"], materials["cost_per_unit"]))
# )

orders = orders.merge(
    products[["product_id", "unit_cost", "unit_price"]],
    how="left",
    on="product_id"
)

# Calculate order-level revenue, cost, and profit
orders["total_revenue"] = orders["quantity"] * orders["unit_price"]
orders["total_cost"] = orders["quantity"] * orders["unit_cost"]
orders["profit_per_unit"] = orders["total_revenue"] - orders["total_cost"]
print(orders.columns)

orders=orders[['order_id', 'product_id', 'material_id', 'quantity', 'production_date',
       'status',  'total_revenue', 'total_cost',
       'profit_per_unit']]

# Shipments
shipments["shipment_date"] = pd.to_datetime(shipments["shipment_date"])
shipments["quantity_shipped"] = shipments["quantity_shipped"].fillna(0)

# Date Dimension
date_fields = pd.concat([orders["production_date"], shipments["shipment_date"]])
dates = pd.to_datetime(date_fields).drop_duplicates().reset_index(drop=True)

dim_date = pd.DataFrame({
    "date_id": dates.dt.strftime("%Y%m%d").astype(int),
    "date_value": dates,
    "year": dates.dt.year,
    "month": dates.dt.month,
    "quarter": dates.dt.quarter
})

# Destination Dimension
unique_destinations = shipments["destination"].dropna().drop_duplicates().reset_index(drop=True)

dim_destination = pd.DataFrame({
    "destination_id": range(1, len(unique_destinations) + 1),
    "destination": unique_destinations
})

shipments = shipments.merge(
    dim_destination, how="left", left_on="destination", right_on="destination"
).drop(columns=["destination"]).rename(columns={"destination_id": "destination_id"})

# --------------------------------------------------------------
# 3. Save to Staging (CSV)
# --------------------------------------------------------------
logger.info("Saving staging files...")

suppliers.to_csv(os.path.join(STAGING_DIR, "stg_suppliers.csv"), index=False)
materials.to_csv(os.path.join(STAGING_DIR, "stg_raw_materials.csv"), index=False)
products.to_csv(os.path.join(STAGING_DIR, "stg_products.csv"), index=False)
orders.to_csv(os.path.join(STAGING_DIR, "stg_production_orders.csv"), index=False)
shipments.to_csv(os.path.join(STAGING_DIR, "stg_shipments.csv"), index=False)
dim_date.to_csv(os.path.join(STAGING_DIR, "stg_dim_date.csv"), index=False)
dim_destination.to_csv(os.path.join(STAGING_DIR, "stg_dim_destination.csv"), index=False)

# --------------------------------------------------------------
# 4. Load into Oracle
# --------------------------------------------------------------
logger.info("Loading into Oracle...")

try:
    suppliers.to_sql("dim_supplier", con=engine, if_exists="append", index=False)
    materials.to_sql("dim_raw_materials", con=engine, if_exists="append", index=False)
    products.to_sql("dim_product_for_manufacturing", con=engine, if_exists="append", index=False)
    orders.to_sql("fact_production_orders", con=engine, if_exists="append", index=False)
    dim_date.to_sql("dim_date_for_manufacturing", con=engine, if_exists="append", index=False)
    dim_destination.to_sql("dim_destination", con=engine, if_exists="append", index=False)
    shipments.to_sql("fact_shipments", con=engine, if_exists="append", index=False)
    logger.info("ETL Completed Successfully ")
    logger.info("------------------Log Ended Here ----------------")
except Exception as e:
    logger.error(f"ETL Failed ❌: {str(e)}")
