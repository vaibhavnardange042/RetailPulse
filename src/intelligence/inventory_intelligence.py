
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# RETAILPULSE - INVENTORY INTELLIGENCE
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILPULSE INVENTORY INTELLIGENCE")
print("=" * 65)


# ==========================================
# 1. LOAD DATASETS
# ==========================================

inventory = pd.read_csv(
    DATA_DIR / "inventory_clean.csv"
)

products = pd.read_csv(
    DATA_DIR / "products_clean.csv"
)

sales = pd.read_csv(
    DATA_DIR / "sales_clean.csv",
    parse_dates=["transaction_date"]
)

stores = pd.read_csv(
    DATA_DIR / "stores_clean.csv"
)

print("\nDatasets loaded successfully!")


# ==========================================
# 2. MERGE INVENTORY WITH PRODUCT DETAILS
# ==========================================

inventory_data = inventory.merge(
    products[
        [
            "product_id",
            "product_name",
            "category",
            "unit_cost",
            "reorder_level"
        ]
    ],
    on="product_id",
    how="left",
    validate="many_to_one"
)

inventory_data = inventory_data.merge(
    stores[["store_id", "store_name"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)


# ==========================================
# 3. CALCULATE SALES DEMAND
# ==========================================

sales_summary = (
    sales.groupby(
        ["product_id", "store_id"],
        as_index=False
    )
    .agg(
        total_units_sold=("quantity", "sum"),
        total_transactions=("transaction_id", "nunique")
    )
)

inventory_data = inventory_data.merge(
    sales_summary,
    on=["product_id", "store_id"],
    how="left"
)

inventory_data["total_units_sold"] = (
    inventory_data["total_units_sold"]
    .fillna(0)
)

inventory_data["total_transactions"] = (
    inventory_data["total_transactions"]
    .fillna(0)
)


# ==========================================
# 4. CALCULATE INVENTORY METRICS
# ==========================================

observation_days = (
    sales["transaction_date"].max()
    - sales["transaction_date"].min()
).days + 1

inventory_data["average_daily_sales"] = (
    inventory_data["total_units_sold"] /
    observation_days
)

inventory_data["days_of_inventory"] = np.divide(
    inventory_data["stock_quantity"],
    inventory_data["average_daily_sales"],
    out=np.full(len(inventory_data), np.nan),
    where=inventory_data["average_daily_sales"].to_numpy() > 0
)

inventory_data["inventory_value"] = (
    inventory_data["stock_quantity"] *
    inventory_data["unit_cost"]
)


# ==========================================
# 5. IDENTIFY STOCK STATUS
# ==========================================

def classify_stock(row):

    if row["stock_quantity"] <= row["reorder_level"]:
        return "LOW STOCK"

    elif row["stock_quantity"] >= max(
        row["reorder_level"] * 4, 30
    ):
        return "EXCESS STOCK"

    else:
        return "HEALTHY STOCK"


inventory_data["stock_status"] = (
    inventory_data.apply(
        classify_stock,
        axis=1
    )
)


# ==========================================
# 6. CALCULATE REORDER QUANTITY
# ==========================================

# Target stock:
# At least 2 times reorder level OR
# 14 days of estimated demand.

inventory_data["target_stock"] = np.maximum(
    inventory_data["reorder_level"] * 2,
    np.ceil(inventory_data["average_daily_sales"] * 14)
)

inventory_data["recommended_reorder_qty"] = np.maximum(
    0,
    inventory_data["target_stock"] -
    inventory_data["stock_quantity"]
)

inventory_data["recommended_reorder_qty"] = (
    inventory_data["recommended_reorder_qty"].astype(int)
)


# ==========================================
# 7. CREATE LOW STOCK REPORT
# ==========================================

low_stock = inventory_data[
    inventory_data["stock_status"] == "LOW STOCK"
].copy()

low_stock = low_stock.sort_values(
    by="stock_quantity"
)


# ==========================================
# 8. CREATE EXCESS STOCK REPORT
# ==========================================

excess_stock = inventory_data[
    inventory_data["stock_status"] == "EXCESS STOCK"
].copy()

excess_stock = excess_stock.sort_values(
    by="stock_quantity",
    ascending=False
)


# ==========================================
# 9. CREATE STORE INVENTORY SUMMARY
# ==========================================

store_inventory = (
    inventory_data.groupby(
        "store_name",
        as_index=False
    )
    .agg(
        total_products=("product_id", "count"),
        total_stock=("stock_quantity", "sum"),
        inventory_value=("inventory_value", "sum"),
        low_stock_items=(
            "stock_status",
            lambda x: (x == "LOW STOCK").sum()
        ),
        excess_stock_items=(
            "stock_status",
            lambda x: (x == "EXCESS STOCK").sum()
        )
    )
)


# ==========================================
# 10. CREATE CATEGORY INVENTORY SUMMARY
# ==========================================

category_inventory = (
    inventory_data.groupby(
        "category",
        as_index=False
    )
    .agg(
        total_stock=("stock_quantity", "sum"),
        inventory_value=("inventory_value", "sum"),
        product_store_combinations=("product_id", "count")
    )
    .sort_values(
        by="inventory_value",
        ascending=False
    )
)


# ==========================================
# 11. SAVE REPORTS
# ==========================================

reports = {
    "inventory_details.csv": inventory_data,
    "low_stock_report.csv": low_stock,
    "excess_stock_report.csv": excess_stock,
    "store_inventory_report.csv": store_inventory,
    "category_inventory_report.csv": category_inventory
}

for filename, df in reports.items():

    df.to_csv(
        REPORT_DIR / filename,
        index=False
    )

    print(f"Generated: {filename}")


# ==========================================
# 12. EXECUTIVE INVENTORY SUMMARY
# ==========================================

total_stock = inventory_data["stock_quantity"].sum()

total_inventory_value = inventory_data[
    "inventory_value"
].sum()

low_stock_count = len(low_stock)

excess_stock_count = len(excess_stock)

healthy_stock_count = len(
    inventory_data[
        inventory_data["stock_status"] == "HEALTHY STOCK"
    ]
)

print("\n" + "=" * 65)
print("INVENTORY PERFORMANCE SUMMARY")
print("=" * 65)

print(f"Total inventory units : {total_stock:,}")

print(
    f"Inventory value       : Rs. {total_inventory_value:,.2f}"
)

print(f"Low stock items       : {low_stock_count}")

print(f"Excess stock items    : {excess_stock_count}")

print(f"Healthy stock items   : {healthy_stock_count}")

print("\nTOP 10 LOW STOCK ITEMS")

print(
    low_stock[
        [
            "product_name",
            "store_name",
            "stock_quantity",
            "reorder_level",
            "recommended_reorder_qty"
        ]
    ]
    .head(10)
    .to_string(index=False)
)

print("\nSTORE INVENTORY PERFORMANCE")

print(
    store_inventory.to_string(index=False)
)

print("\n" + "=" * 65)
print("INVENTORY INTELLIGENCE COMPLETED!")
print("=" * 65)

print("Reports saved at:", REPORT_DIR)
