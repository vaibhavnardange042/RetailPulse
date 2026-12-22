
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ============================================================
# RETAILPULSE - BUSINESS VISUALIZATION MODULE
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
REPORT_DIR = BASE_DIR / "data" / "reports"
CHART_DIR = REPORT_DIR / "charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

print("=" * 65)
print("RETAILPULSE BUSINESS VISUALIZATION")
print("=" * 65)


# ============================================================
# LOAD REPORTS
# ============================================================

def load_report(filename):

    file_path = REPORT_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Report not found: {file_path}"
        )

    return pd.read_csv(file_path)


# ============================================================
# SAVE CHART
# ============================================================

def save_chart(filename):

    output_path = CHART_DIR / filename

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Chart generated: {output_path.name}")


# ============================================================
# 1. PRODUCT REVENUE CHART
# ============================================================

def product_revenue_chart():

    df = load_report("product_performance.csv")

    df = df.sort_values(
        "total_revenue",
        ascending=False
    ).head(10)

    plt.figure(figsize=(12, 7))

    sns.barplot(
        data=df,
        x="total_revenue",
        y="product_name"
    )

    plt.title(
        "Top 10 Products by Revenue",
        fontsize=16,
        fontweight="bold"
    )

    plt.xlabel("Revenue (INR)")
    plt.ylabel("Product")

    save_chart("product_revenue.png")


# ============================================================
# 2. STORE PERFORMANCE CHART
# ============================================================

def store_performance_chart():

    df = load_report("store_performance.csv")

    df = df.sort_values(
        "revenue",
        ascending=False
    )

    plt.figure(figsize=(11, 6))

    sns.barplot(
        data=df,
        x="store_name",
        y="revenue"
    )

    plt.title(
        "Store Revenue Performance",
        fontsize=16,
        fontweight="bold"
    )

    plt.xlabel("Store")
    plt.ylabel("Revenue (INR)")

    plt.xticks(rotation=20)

    save_chart("store_performance.png")


# ============================================================
# 3. MONTHLY REVENUE TREND
# ============================================================

def monthly_revenue_chart():

    df = load_report("monthly_performance.csv")

    df = df.sort_values("month")

    plt.figure(figsize=(12, 6))

    sns.lineplot(
        data=df,
        x="month",
        y="revenue",
        marker="o",
        linewidth=2
    )

    plt.title(
        "Monthly Revenue Trend",
        fontsize=16,
        fontweight="bold"
    )

    plt.xlabel("Month")
    plt.ylabel("Revenue (INR)")

    plt.xticks(rotation=30)

    save_chart("monthly_revenue.png")


# ============================================================
# 4. CATEGORY PERFORMANCE
# ============================================================

def category_performance_chart():

    df = load_report("category_performance.csv")

    df = df.sort_values(
        "revenue",
        ascending=False
    )

    plt.figure(figsize=(11, 6))

    sns.barplot(
        data=df,
        x="category",
        y="revenue"
    )

    plt.title(
        "Revenue by Product Category",
        fontsize=16,
        fontweight="bold"
    )

    plt.xlabel("Category")
    plt.ylabel("Revenue (INR)")

    plt.xticks(rotation=25)

    save_chart("category_performance.png")


# ============================================================
# 5. INVENTORY STOCK STATUS
# ============================================================

def inventory_status_chart():

    df = load_report("inventory_details.csv")

    status_counts = (
        df["stock_status"]
        .value_counts()
        .reset_index()
    )

    status_counts.columns = [
        "stock_status",
        "item_count"
    ]

    plt.figure(figsize=(9, 6))

    sns.barplot(
        data=status_counts,
        x="stock_status",
        y="item_count"
    )

    plt.title(
        "Inventory Stock Status Distribution",
        fontsize=16,
        fontweight="bold"
    )

    plt.xlabel("Stock Status")
    plt.ylabel("Product-Store Combinations")

    save_chart("inventory_status.png")


# ============================================================
# 6. CUSTOMER SEGMENTATION
# ============================================================

def customer_segment_chart():

    df = load_report("customer_segment_report.csv")

    df = df.sort_values(
        "customer_count",
        ascending=False
    )

    plt.figure(figsize=(12, 7))

    sns.barplot(
        data=df,
        x="customer_count",
        y="customer_category"
    )

    plt.title(
        "Customer Segmentation Analysis",
        fontsize=16,
        fontweight="bold"
    )

    plt.xlabel("Number of Customers")
    plt.ylabel("Customer Segment")

    save_chart("customer_segmentation.png")


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():

    print("\nGenerating business charts...\n")

    product_revenue_chart()

    store_performance_chart()

    monthly_revenue_chart()

    category_performance_chart()

    inventory_status_chart()

    customer_segment_chart()

    print("\n" + "=" * 65)
    print("ALL BUSINESS CHARTS GENERATED SUCCESSFULLY!")
    print("=" * 65)

    print(f"Charts saved in: {CHART_DIR}")


if __name__ == "__main__":
    main()
