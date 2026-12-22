
import numpy as np
import pandas as pd
from pathlib import Path

# ==============================================
# RETAILPULSE - SALES & PROFITABILITY ANALYTICS
# ==============================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILPULSE SALES & PROFITABILITY ANALYTICS")
print("=" * 65)


# ==============================================
# 1. LOAD CLEAN DATASETS
# ==============================================

sales = pd.read_csv(
    DATA_DIR / "sales_clean.csv",
    parse_dates=["transaction_date"]
)

products = pd.read_csv(
    DATA_DIR / "products_clean.csv"
)

stores = pd.read_csv(
    DATA_DIR / "stores_clean.csv"
)

print("\nBusiness datasets loaded successfully!")


# ==============================================
# 2. MERGE SALES AND PRODUCT INFORMATION
# ==============================================

sales_data = sales.merge(
    products[
        [
            "product_id",
            "product_name",
            "category",
            "unit_cost"
        ]
    ],
    on="product_id",
    how="left",
    validate="many_to_one"
)

# Attach store names

sales_data = sales_data.merge(
    stores[["store_id", "store_name"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)


# ==============================================
# 3. CALCULATE BUSINESS METRICS
# ==============================================

sales_data["gross_sales"] = (
    sales_data["quantity"] *
    sales_data["unit_price"]
)

sales_data["discount_amount"] = (
    sales_data["gross_sales"] *
    sales_data["discount_pct"] / 100
)

sales_data["net_revenue"] = (
    sales_data["gross_sales"] -
    sales_data["discount_amount"]
)

sales_data["total_cost"] = (
    sales_data["quantity"] *
    sales_data["unit_cost"]
)

sales_data["gross_profit"] = (
    sales_data["net_revenue"] -
    sales_data["total_cost"]
)

# Avoid division by zero

sales_data["profit_margin_pct"] = np.divide(
    sales_data["gross_profit"] * 100,
    sales_data["net_revenue"],
    out=np.zeros(len(sales_data), dtype=float),
    where=sales_data["net_revenue"].to_numpy() != 0
)


# ==============================================
# 4. OVERALL BUSINESS PERFORMANCE
# ==============================================

total_revenue = sales_data["net_revenue"].sum()

total_cost = sales_data["total_cost"].sum()

total_profit = sales_data["gross_profit"].sum()

total_orders = sales_data["transaction_id"].nunique()

total_units = sales_data["quantity"].sum()

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0 else 0
)

overall_profit_margin = (
    total_profit / total_revenue * 100
    if total_revenue > 0 else 0
)

total_discounts = sales_data["discount_amount"].sum()


# ==============================================
# 5. PRODUCT PERFORMANCE ANALYSIS
# ==============================================

product_performance = (
    sales_data.groupby(
        ["product_id", "product_name", "category"],
        as_index=False
    )
    .agg(
        units_sold=("quantity", "sum"),
        total_revenue=("net_revenue", "sum"),
        total_cost=("total_cost", "sum"),
        gross_profit=("gross_profit", "sum"),
        total_orders=("transaction_id", "nunique")
    )
)

product_performance["profit_margin_pct"] = (
    product_performance["gross_profit"] /
    product_performance["total_revenue"] * 100
).fillna(0)

product_performance = product_performance.sort_values(
    by="total_revenue",
    ascending=False
)

top_revenue_products = product_performance.head(10)


# ==============================================
# 6. CATEGORY PERFORMANCE ANALYSIS
# ==============================================

category_performance = (
    sales_data.groupby("category", as_index=False)
    .agg(
        units_sold=("quantity", "sum"),
        revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .sort_values(
        by="revenue",
        ascending=False
    )
)


# ==============================================
# 7. STORE PERFORMANCE ANALYSIS
# ==============================================

store_performance = (
    sales_data.groupby("store_name", as_index=False)
    .agg(
        total_orders=("transaction_id", "nunique"),
        units_sold=("quantity", "sum"),
        revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .sort_values(
        by="revenue",
        ascending=False
    )
)


# ==============================================
# 8. MONTHLY REVENUE ANALYSIS
# ==============================================

sales_data["month"] = (
    sales_data["transaction_date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_performance = (
    sales_data.groupby("month", as_index=False)
    .agg(
        revenue=("net_revenue", "sum"),
        gross_profit=("gross_profit", "sum"),
        total_orders=("transaction_id", "nunique")
    )
    .sort_values("month")
)

monthly_performance["revenue_growth_pct"] = (
    monthly_performance["revenue"]
    .pct_change() * 100
).fillna(0)


# ==============================================
# 9. CUSTOMER PERFORMANCE
# ==============================================

customer_performance = (
    sales_data.groupby("customer_id", as_index=False)
    .agg(
        total_orders=("transaction_id", "nunique"),
        total_spending=("net_revenue", "sum"),
        total_units=("quantity", "sum")
    )
    .sort_values(
        by="total_spending",
        ascending=False
    )
)

top_customers = customer_performance.head(10)


# ==============================================
# 10. SAVE BUSINESS REPORTS
# ==============================================

reports = {
    "sales_details.csv": sales_data,
    "product_performance.csv": product_performance,
    "category_performance.csv": category_performance,
    "store_performance.csv": store_performance,
    "monthly_performance.csv": monthly_performance,
    "customer_performance.csv": customer_performance,
    "top_customers.csv": top_customers
}

for filename, df in reports.items():

    df.to_csv(
        REPORT_DIR / filename,
        index=False
    )

    print(f"Report generated: {filename}")


# ==============================================
# 11. DISPLAY EXECUTIVE BUSINESS SUMMARY
# ==============================================

print("\n" + "=" * 65)
print("EXECUTIVE BUSINESS PERFORMANCE SUMMARY")
print("=" * 65)

print(f"Total revenue        : Rs. {total_revenue:,.2f}")
print(f"Total cost           : Rs. {total_cost:,.2f}")
print(f"Gross profit         : Rs. {total_profit:,.2f}")
print(f"Total discounts      : Rs. {total_discounts:,.2f}")
print(f"Total orders         : {total_orders:,}")
print(f"Total units sold     : {total_units:,}")
print(f"Average order value  : Rs. {average_order_value:,.2f}")
print(f"Profit margin        : {overall_profit_margin:.2f}%")


print("\nTOP 5 PRODUCTS BY REVENUE")

print(
    product_performance[
        ["product_name", "total_revenue", "gross_profit"]
    ]
    .head(5)
    .to_string(index=False)
)


print("\nSTORE PERFORMANCE")

print(
    store_performance.to_string(index=False)
)


print("\nMONTHLY REVENUE")

print(
    monthly_performance.to_string(index=False)
)


print("\nTOP 5 CUSTOMERS")

print(
    top_customers.head(5).to_string(index=False)
)


# ==============================================
# 12. FINAL STATUS
# ==============================================

print("\n" + "=" * 65)
print("SALES ANALYTICS COMPLETED SUCCESSFULLY!")
print("=" * 65)

print("Reports saved in:", REPORT_DIR)
