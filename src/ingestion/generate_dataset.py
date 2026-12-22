
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# RETAILPULSE - BUSINESS DATA GENERATOR
# ==========================================

# Reproducible random numbers
rng = np.random.default_rng(42)

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA = PROJECT_ROOT / "data" / "raw"
RAW_DATA.mkdir(parents=True, exist_ok=True)

print("=" * 50)
print("RETAILPULSE DATA GENERATION STARTED")
print("=" * 50)


# ==========================================
# 1. GENERATE PRODUCTS DATASET
# ==========================================

products_list = [
    ("Laptop", "Electronics", 35000, 55000),
    ("Mouse", "Accessories", 250, 600),
    ("Keyboard", "Accessories", 500, 1500),
    ("Monitor", "Electronics", 7000, 15000),
    ("Headphones", "Accessories", 800, 3000),
    ("Smartphone", "Electronics", 12000, 30000),
    ("Tablet", "Electronics", 10000, 25000),
    ("Printer", "Electronics", 5000, 12000),
    ("Webcam", "Accessories", 1000, 3500),
    ("Speaker", "Accessories", 1500, 5000),
    ("Router", "Networking", 1200, 4000),
    ("SSD", "Storage", 2000, 6000),
    ("RAM", "Components", 1500, 4500),
    ("Motherboard", "Components", 5000, 12000),
    ("Graphics Card", "Components", 15000, 45000),
    ("Power Bank", "Accessories", 700, 2500),
    ("Smart Watch", "Wearables", 2000, 8000),
    ("USB Drive", "Storage", 300, 1200),
    ("External HDD", "Storage", 2500, 6000),
    ("Microphone", "Accessories", 1200, 4500),
    ("Gaming Chair", "Furniture", 5000, 15000),
    ("Projector", "Electronics", 15000, 35000),
    ("UPS", "Electronics", 2000, 7000),
    ("Cooling Pad", "Accessories", 500, 1800),
    ("Laptop Bag", "Accessories", 500, 2000),
    ("Ethernet Cable", "Networking", 100, 500),
    ("WiFi Adapter", "Networking", 400, 1500),
    ("Graphics Tablet", "Electronics", 3000, 10000),
    ("Docking Station", "Accessories", 2500, 8000),
    ("TV", "Electronics", 18000, 50000)
]

products = pd.DataFrame(
    products_list,
    columns=[
        "product_name",
        "category",
        "unit_cost",
        "selling_price"
    ]
)

products.insert(
    0,
    "product_id",
    [f"P{i:03d}" for i in range(1, 31)]
)

products["reorder_level"] = rng.integers(
    5, 25, size=len(products)
)

products.to_csv(
    RAW_DATA / "products.csv",
    index=False
)

print("Products dataset generated!")


# ==========================================
# 2. GENERATE CUSTOMERS DATASET
# ==========================================

number_of_customers = 300

cities = [
    "Nagpur", "Pune", "Mumbai",
    "Nashik", "Delhi", "Bangalore",
    "Hyderabad", "Chennai"
]

customers = pd.DataFrame({
    "customer_id": [
        f"C{i:04d}"
        for i in range(1, number_of_customers + 1)
    ],
    "customer_name": [
        f"Customer_{i:04d}"
        for i in range(1, number_of_customers + 1)
    ],
    "city": rng.choice(cities, number_of_customers),
    "customer_segment": rng.choice(
        ["Regular", "Premium", "Wholesale"],
        number_of_customers,
        p=[0.60, 0.25, 0.15]
    )
})

customers.to_csv(
    RAW_DATA / "customers.csv",
    index=False
)

print("Customers dataset generated!")


# ==========================================
# 3. GENERATE STORES DATASET
# ==========================================

stores = pd.DataFrame({
    "store_id": ["S001", "S002", "S003", "S004", "S005"],
    "store_name": [
        "Nagpur Central",
        "Pune Store",
        "Mumbai Store",
        "Nashik Store",
        "Hyderabad Store"
    ],
    "city": [
        "Nagpur",
        "Pune",
        "Mumbai",
        "Nashik",
        "Hyderabad"
    ]
})

stores.to_csv(
    RAW_DATA / "stores.csv",
    index=False
)

print("Stores dataset generated!")


# ==========================================
# 4. GENERATE SALES DATASET
# ==========================================

number_of_sales = 2500

sales = pd.DataFrame({
    "transaction_id": [
        f"T{i:05d}"
        for i in range(1, number_of_sales + 1)
    ],

    "transaction_date": (
        pd.Timestamp.today().normalize()
        - pd.to_timedelta(
            rng.integers(0, 180, number_of_sales),
            unit="D"
        )
    ),

    "product_id": rng.choice(
        products["product_id"],
        number_of_sales
    ),

    "customer_id": rng.choice(
        customers["customer_id"],
        number_of_sales
    ),

    "store_id": rng.choice(
        stores["store_id"],
        number_of_sales
    ),

    "quantity": rng.integers(
        1, 6, number_of_sales
    ),

    "discount_pct": rng.choice(
        [0, 5, 10, 15],
        number_of_sales,
        p=[0.50, 0.25, 0.20, 0.05]
    )
})

# Attach product selling prices
sales = sales.merge(
    products[["product_id", "selling_price"]],
    on="product_id",
    how="left"
)

sales = sales.rename(
    columns={"selling_price": "unit_price"}
)

sales.to_csv(
    RAW_DATA / "sales.csv",
    index=False
)

print("Sales dataset generated!")


# ==========================================
# 5. GENERATE INVENTORY DATASET
# ==========================================

inventory = pd.MultiIndex.from_product(
    [
        products["product_id"],
        stores["store_id"]
    ],
    names=["product_id", "store_id"]
).to_frame(index=False)

inventory["stock_quantity"] = rng.integers(
    0, 101, size=len(inventory)
)

inventory["last_updated"] = pd.Timestamp.today().normalize()

inventory.to_csv(
    RAW_DATA / "inventory.csv",
    index=False
)

print("Inventory dataset generated!")


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n" + "=" * 50)
print("DATA GENERATION COMPLETED")
print("=" * 50)

datasets = [
    "products.csv",
    "customers.csv",
    "stores.csv",
    "sales.csv",
    "inventory.csv"
]

for filename in datasets:

    file_path = RAW_DATA / filename

    df = pd.read_csv(file_path)

    print(
        f"{filename:<20} | "
        f"Rows: {len(df):>5}"
    )

print("\nAll datasets saved in data/raw/")
print("RetailPulse data generation successful!")
