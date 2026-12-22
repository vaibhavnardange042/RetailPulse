
import pandas as pd
from pathlib import Path

# ==========================================
# RETAILPULSE - DATA CLEANING
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("RETAILPULSE DATA CLEANING STARTED")
print("=" * 60)


# ==========================================
# 1. LOAD RAW DATASETS
# ==========================================

datasets = {
    "products": pd.read_csv(RAW_DIR / "products.csv"),
    "customers": pd.read_csv(RAW_DIR / "customers.csv"),
    "stores": pd.read_csv(RAW_DIR / "stores.csv"),
    "sales": pd.read_csv(RAW_DIR / "sales.csv"),
    "inventory": pd.read_csv(RAW_DIR / "inventory.csv")
}

print("\nRaw datasets loaded successfully!")


# ==========================================
# 2. INITIALIZE CLEANING REPORT
# ==========================================

cleaning_report = []


def record_cleaning(dataset, operation, removed):

    cleaning_report.append({
        "dataset": dataset,
        "operation": operation,
        "records_removed": int(removed)
    })


# ==========================================
# 3. REMOVE DUPLICATE RECORDS
# ==========================================

for name, df in datasets.items():

    before = len(df)

    df = df.drop_duplicates()

    record_cleaning(
        name,
        "Duplicate rows removed",
        before - len(df)
    )

    datasets[name] = df


# ==========================================
# 4. REMOVE DUPLICATE IDENTIFIERS
# ==========================================

primary_keys = {
    "products": ["product_id"],
    "customers": ["customer_id"],
    "stores": ["store_id"],
    "sales": ["transaction_id"],
    "inventory": ["product_id", "store_id"]
}

for name, keys in primary_keys.items():

    df = datasets[name]

    before = len(df)

    df = df.drop_duplicates(
        subset=keys,
        keep="first"
    )

    record_cleaning(
        name,
        "Duplicate identifiers removed",
        before - len(df)
    )

    datasets[name] = df


# ==========================================
# 5. HANDLE MISSING VALUES
# ==========================================

required_columns = {
    "products": [
        "product_id", "product_name", "category",
        "unit_cost", "selling_price", "reorder_level"
    ],
    "customers": [
        "customer_id", "customer_name",
        "city", "customer_segment"
    ],
    "stores": [
        "store_id", "store_name", "city"
    ],
    "sales": [
        "transaction_id", "transaction_date",
        "product_id", "customer_id", "store_id",
        "quantity", "unit_price", "discount_pct"
    ],
    "inventory": [
        "product_id", "store_id",
        "stock_quantity", "last_updated"
    ]
}

for name, columns in required_columns.items():

    df = datasets[name]

    before = len(df)

    df = df.dropna(subset=columns)

    record_cleaning(
        name,
        "Rows with missing required values removed",
        before - len(df)
    )

    datasets[name] = df


# ==========================================
# 6. VALIDATE FOREIGN KEY RELATIONSHIPS
# ==========================================

products = datasets["products"]
customers = datasets["customers"]
stores = datasets["stores"]

sales = datasets["sales"]
inventory = datasets["inventory"]


# Validate sales product IDs

before = len(sales)

sales = sales[
    sales["product_id"].isin(products["product_id"])
]

record_cleaning(
    "sales",
    "Invalid product references removed",
    before - len(sales)
)


# Validate sales customer IDs

before = len(sales)

sales = sales[
    sales["customer_id"].isin(customers["customer_id"])
]

record_cleaning(
    "sales",
    "Invalid customer references removed",
    before - len(sales)
)


# Validate sales store IDs

before = len(sales)

sales = sales[
    sales["store_id"].isin(stores["store_id"])
]

record_cleaning(
    "sales",
    "Invalid store references removed",
    before - len(sales)
)


# Validate inventory product IDs

before = len(inventory)

inventory = inventory[
    inventory["product_id"].isin(products["product_id"])
]

record_cleaning(
    "inventory",
    "Invalid product references removed",
    before - len(inventory)
)


# Validate inventory store IDs

before = len(inventory)

inventory = inventory[
    inventory["store_id"].isin(stores["store_id"])
]

record_cleaning(
    "inventory",
    "Invalid store references removed",
    before - len(inventory)
)


# ==========================================
# 7. VALIDATE SALES NUMERIC VALUES
# ==========================================

before = len(sales)

sales["quantity"] = pd.to_numeric(
    sales["quantity"],
    errors="coerce"
)

sales["unit_price"] = pd.to_numeric(
    sales["unit_price"],
    errors="coerce"
)

sales["discount_pct"] = pd.to_numeric(
    sales["discount_pct"],
    errors="coerce"
)

sales = sales.dropna(
    subset=["quantity", "unit_price", "discount_pct"]
)

sales = sales[
    (sales["quantity"] > 0) &
    (sales["unit_price"] > 0) &
    (sales["discount_pct"].between(0, 100))
]

record_cleaning(
    "sales",
    "Invalid numeric sales records removed",
    before - len(sales)
)


# ==========================================
# 8. VALIDATE PRODUCT PRICES
# ==========================================

before = len(products)

products["unit_cost"] = pd.to_numeric(
    products["unit_cost"],
    errors="coerce"
)

products["selling_price"] = pd.to_numeric(
    products["selling_price"],
    errors="coerce"
)

products = products.dropna(
    subset=["unit_cost", "selling_price"]
)

products = products[
    (products["unit_cost"] > 0) &
    (products["selling_price"] > 0)
]

record_cleaning(
    "products",
    "Invalid product prices removed",
    before - len(products)
)


# ==========================================
# 9. VALIDATE INVENTORY QUANTITIES
# ==========================================

before = len(inventory)

inventory["stock_quantity"] = pd.to_numeric(
    inventory["stock_quantity"],
    errors="coerce"
)

inventory = inventory.dropna(
    subset=["stock_quantity"]
)

inventory = inventory[
    inventory["stock_quantity"] >= 0
]

record_cleaning(
    "inventory",
    "Invalid inventory records removed",
    before - len(inventory)
)


# ==========================================
# 10. STANDARDIZE DATE COLUMNS
# ==========================================

sales["transaction_date"] = pd.to_datetime(
    sales["transaction_date"],
    errors="coerce"
)

before = len(sales)

sales = sales.dropna(
    subset=["transaction_date"]
)

record_cleaning(
    "sales",
    "Invalid transaction dates removed",
    before - len(sales)
)

inventory["last_updated"] = pd.to_datetime(
    inventory["last_updated"],
    errors="coerce"
)

before = len(inventory)

inventory = inventory.dropna(
    subset=["last_updated"]
)

record_cleaning(
    "inventory",
    "Invalid inventory dates removed",
    before - len(inventory)
)


# ==========================================
# 11. SAVE CLEAN DATASETS
# ==========================================

datasets["products"] = products
datasets["customers"] = customers
datasets["stores"] = stores
datasets["sales"] = sales
datasets["inventory"] = inventory

for name, df in datasets.items():

    output_path = PROCESSED_DIR / f"{name}_clean.csv"

    df.to_csv(
        output_path,
        index=False
    )

    print(f"{name}_clean.csv saved | Rows: {len(df)}")


# ==========================================
# 12. GENERATE CLEANING REPORT
# ==========================================

report = pd.DataFrame(cleaning_report)

report_path = PROCESSED_DIR / "cleaning_report.csv"

report.to_csv(
    report_path,
    index=False
)


# ==========================================
# 13. DISPLAY FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("DATA CLEANING SUMMARY")
print("=" * 60)

print(
    report.to_string(index=False)
)

print("\nFinal dataset sizes:")

for name, df in datasets.items():

    print(f"{name:<12}: {len(df)} rows")

print("\nCleaning report saved:", report_path)

print("\nRETAILPULSE DATA CLEANING COMPLETED!")
