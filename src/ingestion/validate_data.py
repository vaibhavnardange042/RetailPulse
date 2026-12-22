
import pandas as pd
from pathlib import Path

# ==========================================
# RETAILPULSE - DATA QUALITY VALIDATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("RETAILPULSE DATA QUALITY VALIDATION")
print("=" * 60)


# ==========================================
# 1. LOAD DATASETS
# ==========================================

products = pd.read_csv(RAW_DATA / "products.csv")
customers = pd.read_csv(RAW_DATA / "customers.csv")
stores = pd.read_csv(RAW_DATA / "stores.csv")
sales = pd.read_csv(RAW_DATA / "sales.csv")
inventory = pd.read_csv(RAW_DATA / "inventory.csv")

print("\nAll datasets loaded successfully!")


# ==========================================
# 2. VALIDATION REPORT FUNCTION
# ==========================================

report = []


def add_result(dataset, check, issue_count, details):

    report.append({
        "dataset": dataset,
        "validation_check": check,
        "issue_count": issue_count,
        "status": "PASS" if issue_count == 0 else "FAIL",
        "details": details
    })


# ==========================================
# 3. CHECK MISSING VALUES
# ==========================================

datasets = {
    "products": products,
    "customers": customers,
    "stores": stores,
    "sales": sales,
    "inventory": inventory
}

for name, df in datasets.items():

    missing_count = int(df.isna().sum().sum())

    add_result(
        name,
        "Missing values",
        missing_count,
        f"Total missing cells: {missing_count}"
    )


# ==========================================
# 4. CHECK DUPLICATE RECORDS
# ==========================================

for name, df in datasets.items():

    duplicate_count = int(df.duplicated().sum())

    add_result(
        name,
        "Duplicate rows",
        duplicate_count,
        f"Total duplicate rows: {duplicate_count}"
    )


# ==========================================
# 5. CHECK DUPLICATE IDENTIFIERS
# ==========================================

primary_keys = {
    "products": (products, ["product_id"]),
    "customers": (customers, ["customer_id"]),
    "stores": (stores, ["store_id"]),
    "sales": (sales, ["transaction_id"]),
    "inventory": (inventory, ["product_id", "store_id"])
}

for name, (df, keys) in primary_keys.items():

    duplicate_ids = int(
        df.duplicated(subset=keys).sum()
    )

    add_result(
        name,
        "Duplicate identifiers",
        duplicate_ids,
        f"Duplicate key combinations: {duplicate_ids}"
    )


# ==========================================
# 6. VALIDATE FOREIGN KEYS
# ==========================================

checks = [
    (
        "sales",
        "Invalid product IDs",
        sales["product_id"].isin(products["product_id"]),
        "Product references"
    ),
    (
        "sales",
        "Invalid customer IDs",
        sales["customer_id"].isin(customers["customer_id"]),
        "Customer references"
    ),
    (
        "sales",
        "Invalid store IDs",
        sales["store_id"].isin(stores["store_id"]),
        "Store references"
    ),
    (
        "inventory",
        "Invalid product IDs",
        inventory["product_id"].isin(products["product_id"]),
        "Product references"
    ),
    (
        "inventory",
        "Invalid store IDs",
        inventory["store_id"].isin(stores["store_id"]),
        "Store references"
    )
]

for name, check_name, valid_mask, details in checks:

    invalid_count = int((~valid_mask).sum())

    add_result(
        name,
        check_name,
        invalid_count,
        details
    )


# ==========================================
# 7. CHECK INVALID SALES VALUES
# ==========================================

invalid_quantity = int(
    (sales["quantity"] <= 0).sum()
)

add_result(
    "sales",
    "Invalid quantity",
    invalid_quantity,
    "Quantity must be greater than zero"
)

invalid_price = int(
    (sales["unit_price"] <= 0).sum()
)

add_result(
    "sales",
    "Invalid unit price",
    invalid_price,
    "Unit price must be greater than zero"
)

invalid_discount = int(
    (
        (sales["discount_pct"] < 0) |
        (sales["discount_pct"] > 100)
    ).sum()
)

add_result(
    "sales",
    "Invalid discount",
    invalid_discount,
    "Discount must be between 0 and 100"
)


# ==========================================
# 8. CHECK INVALID PRODUCT PRICES
# ==========================================

invalid_product_prices = int(
    (
        (products["unit_cost"] <= 0) |
        (products["selling_price"] <= 0)
    ).sum()
)

add_result(
    "products",
    "Invalid product prices",
    invalid_product_prices,
    "Product cost and selling price must be positive"
)


# ==========================================
# 9. CHECK INVALID INVENTORY
# ==========================================

invalid_stock = int(
    (inventory["stock_quantity"] < 0).sum()
)

add_result(
    "inventory",
    "Invalid stock quantity",
    invalid_stock,
    "Stock cannot be negative"
)


# ==========================================
# 10. CHECK DATE VALIDITY
# ==========================================

sales_dates = pd.to_datetime(
    sales["transaction_date"],
    errors="coerce"
)

invalid_dates = int(sales_dates.isna().sum())

add_result(
    "sales",
    "Invalid transaction dates",
    invalid_dates,
    "Transaction dates must be valid"
)


# ==========================================
# 11. GENERATE QUALITY REPORT
# ==========================================

quality_report = pd.DataFrame(report)

report_path = REPORT_DIR / "data_quality_report.csv"

quality_report.to_csv(
    report_path,
    index=False
)


# ==========================================
# 12. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 60)
print("DATA QUALITY VALIDATION RESULTS")
print("=" * 60)

print(
    quality_report[
        ["dataset", "validation_check", "issue_count", "status"]
    ].to_string(index=False)
)

total_checks = len(quality_report)

passed_checks = int(
    (quality_report["status"] == "PASS").sum()
)

failed_checks = total_checks - passed_checks

print("\n" + "=" * 60)
print("FINAL VALIDATION SUMMARY")
print("=" * 60)

print("Total checks :", total_checks)
print("Passed checks:", passed_checks)
print("Failed checks:", failed_checks)

print(f"\nReport saved at: {report_path}")

print("\nDATA VALIDATION COMPLETED!")
