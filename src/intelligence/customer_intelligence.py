
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# RETAILPULSE - CUSTOMER INTELLIGENCE
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILPULSE CUSTOMER INTELLIGENCE")
print("=" * 65)


# ==========================================
# 1. LOAD DATASETS
# ==========================================

customers = pd.read_csv(
    DATA_DIR / "customers_clean.csv"
)

sales = pd.read_csv(
    DATA_DIR / "sales_clean.csv",
    parse_dates=["transaction_date"]
)

print("\nCustomer and sales datasets loaded!")


# ==========================================
# 2. CALCULATE TRANSACTION REVENUE
# ==========================================

sales["gross_sales"] = (
    sales["quantity"] * sales["unit_price"]
)

sales["discount_amount"] = (
    sales["gross_sales"] *
    sales["discount_pct"] / 100
)

sales["net_revenue"] = (
    sales["gross_sales"] -
    sales["discount_amount"]
)


# ==========================================
# 3. DEFINE ANALYSIS REFERENCE DATE
# ==========================================

# Use latest transaction date in the dataset.
# This avoids treating a partial historical dataset
# as though it contains today's transactions.

reference_date = sales["transaction_date"].max()

print("\nAnalysis reference date:", reference_date.date())


# ==========================================
# 4. CALCULATE RFM METRICS
# ==========================================

customer_rfm = (
    sales.groupby("customer_id")
    .agg(
        last_purchase=("transaction_date", "max"),
        frequency=("transaction_id", "nunique"),
        monetary=("net_revenue", "sum"),
        total_units=("quantity", "sum")
    )
    .reset_index()
)

customer_rfm["recency"] = (
    reference_date -
    customer_rfm["last_purchase"]
).dt.days


# ==========================================
# 5. MERGE CUSTOMER INFORMATION
# ==========================================

customer_analysis = customers.merge(
    customer_rfm,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

# Customers without transactions

numeric_columns = [
    "frequency",
    "monetary",
    "total_units"
]

customer_analysis[numeric_columns] = (
    customer_analysis[numeric_columns]
    .fillna(0)
)

customer_analysis["frequency"] = (
    customer_analysis["frequency"].astype(int)
)

customer_analysis["total_units"] = (
    customer_analysis["total_units"].astype(int)
)

# Recency remains missing for customers
# who have never purchased.


# ==========================================
# 6. CUSTOMER SEGMENTATION
# ==========================================

# Calculate thresholds from customers who purchased.

active_customers = customer_analysis[
    customer_analysis["frequency"] > 0
]

frequency_threshold = active_customers[
    "frequency"
].quantile(0.75)

monetary_threshold = active_customers[
    "monetary"
].quantile(0.75)


def classify_customer(row):

    if row["frequency"] == 0:
        return "NO PURCHASE"

    elif (
        row["frequency"] >= frequency_threshold
        and row["monetary"] >= monetary_threshold
    ):
        return "VIP CUSTOMER"

    elif row["frequency"] >= frequency_threshold:
        return "LOYAL CUSTOMER"

    elif row["monetary"] >= monetary_threshold:
        return "HIGH VALUE CUSTOMER"

    elif row["recency"] > 60:
        return "INACTIVE CUSTOMER"

    else:
        return "REGULAR CUSTOMER"


customer_analysis["customer_category"] = (
    customer_analysis.apply(
        classify_customer,
        axis=1
    )
)


# ==========================================
# 7. CUSTOMER SEGMENT SUMMARY
# ==========================================

segment_summary = (
    customer_analysis.groupby(
        "customer_category",
        as_index=False
    )
    .agg(
        customer_count=("customer_id", "count"),
        total_revenue=("monetary", "sum"),
        average_spending=("monetary", "mean"),
        total_orders=("frequency", "sum")
    )
    .sort_values(
        by="total_revenue",
        ascending=False
    )
)


# ==========================================
# 8. CITY PERFORMANCE ANALYSIS
# ==========================================

city_performance = (
    customer_analysis.groupby(
        "city",
        as_index=False
    )
    .agg(
        customer_count=("customer_id", "count"),
        total_revenue=("monetary", "sum"),
        total_orders=("frequency", "sum"),
        average_spending=("monetary", "mean")
    )
    .sort_values(
        by="total_revenue",
        ascending=False
    )
)


# ==========================================
# 9. TOP CUSTOMERS
# ==========================================

top_customers = (
    customer_analysis.sort_values(
        by="monetary",
        ascending=False
    )
    .head(10)
)


# ==========================================
# 10. INACTIVE CUSTOMER ANALYSIS
# ==========================================

inactive_customers = customer_analysis[
    (customer_analysis["frequency"] > 0) &
    (customer_analysis["recency"] > 60)
].copy()

inactive_customers = inactive_customers.sort_values(
    by="recency",
    ascending=False
)


# ==========================================
# 11. CUSTOMER RETENTION METRICS
# ==========================================

total_customers = len(customer_analysis)

purchasing_customers = int(
    (customer_analysis["frequency"] > 0).sum()
)

non_purchasing_customers = (
    total_customers - purchasing_customers
)

customer_purchase_rate = (
    purchasing_customers / total_customers * 100
    if total_customers > 0 else 0
)


# ==========================================
# 12. SAVE CUSTOMER REPORTS
# ==========================================

reports = {
    "customer_rfm_report.csv": customer_analysis,
    "customer_segment_report.csv": segment_summary,
    "city_performance_report.csv": city_performance,
    "top_customers_report.csv": top_customers,
    "inactive_customers_report.csv": inactive_customers
}

for filename, df in reports.items():

    df.to_csv(
        REPORT_DIR / filename,
        index=False
    )

    print("Report generated:", filename)


# ==========================================
# 13. DISPLAY BUSINESS SUMMARY
# ==========================================

print("\n" + "=" * 65)
print("CUSTOMER PERFORMANCE SUMMARY")
print("=" * 65)

print("Total customers           :", total_customers)

print("Customers with purchases  :", purchasing_customers)

print("Customers without purchases:", non_purchasing_customers)

print(
    f"Customer purchase rate    : {customer_purchase_rate:.2f}%"
)

print("Inactive customers        :", len(inactive_customers))


print("\nCUSTOMER SEGMENT PERFORMANCE")

print(
    segment_summary.to_string(index=False)
)


print("\nTOP 10 CUSTOMERS")

print(
    top_customers[
        [
            "customer_id",
            "city",
            "frequency",
            "monetary",
            "recency",
            "customer_category"
        ]
    ].to_string(index=False)
)


print("\nCITY PERFORMANCE")

print(
    city_performance.to_string(index=False)
)


# ==========================================
# 14. FINAL STATUS
# ==========================================

print("\n" + "=" * 65)
print("CUSTOMER INTELLIGENCE COMPLETED!")
print("=" * 65)

print("Reports saved at:", REPORT_DIR)
