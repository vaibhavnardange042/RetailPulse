
from pathlib import Path
import pandas as pd

# ============================================================
# RETAILPULSE - EXECUTIVE SUMMARY REPORT
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
REPORT_DIR = BASE_DIR / "data" / "reports"

print("=" * 65)
print("RETAILPULSE EXECUTIVE SUMMARY REPORT")
print("=" * 65)


def load_report(filename):

    file_path = REPORT_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required report not found: {file_path}"
        )

    return pd.read_csv(file_path)


def main():

    # Load existing business reports
    sales = load_report("sales_details.csv")
    inventory = load_report("inventory_details.csv")
    customers = load_report("customer_segment_report.csv")
    products = load_report("product_performance.csv")
    stores = load_report("store_performance.csv")

    # --------------------------------------------------------
    # SALES PERFORMANCE
    # --------------------------------------------------------

    total_revenue = sales["net_revenue"].sum()
    total_cost = sales["total_cost"].sum()
    gross_profit = sales["gross_profit"].sum()

    total_orders = sales["transaction_id"].nunique()
    total_units = sales["quantity"].sum()

    profit_margin = (
        gross_profit / total_revenue * 100
        if total_revenue else 0
    )

    average_order_value = (
        total_revenue / total_orders
        if total_orders else 0
    )

    # --------------------------------------------------------
    # INVENTORY PERFORMANCE
    # --------------------------------------------------------

    total_stock = inventory["stock_quantity"].sum()
    inventory_value = inventory["inventory_value"].sum()

    low_stock = (
        inventory["stock_status"] == "LOW STOCK"
    ).sum()

    excess_stock = (
        inventory["stock_status"] == "EXCESS STOCK"
    ).sum()

    healthy_stock = (
        inventory["stock_status"] == "HEALTHY STOCK"
    ).sum()

    # --------------------------------------------------------
    # CUSTOMER PERFORMANCE
    # --------------------------------------------------------

    total_customers = customers["customer_count"].sum()

    vip_customers = customers.loc[
        customers["customer_category"] == "VIP CUSTOMER",
        "customer_count"
    ].sum()

    inactive_customers = customers.loc[
        customers["customer_category"] == "INACTIVE CUSTOMER",
        "customer_count"
    ].sum()

    # --------------------------------------------------------
    # PRODUCT AND STORE PERFORMANCE
    # --------------------------------------------------------

    top_product = products.loc[
        products["total_revenue"].idxmax(),
        "product_name"
    ]

    top_store = stores.loc[
        stores["revenue"].idxmax(),
        "store_name"
    ]

    # --------------------------------------------------------
    # BUILD EXECUTIVE SUMMARY
    # --------------------------------------------------------

    summary = [
        ["Total Revenue (INR)", total_revenue],
        ["Total Cost (INR)", total_cost],
        ["Gross Profit (INR)", gross_profit],
        ["Profit Margin (%)", round(profit_margin, 2)],
        ["Total Orders", total_orders],
        ["Total Units Sold", total_units],
        ["Average Order Value (INR)", round(average_order_value, 2)],
        ["Total Inventory Units", total_stock],
        ["Inventory Value (INR)", inventory_value],
        ["Low Stock Items", low_stock],
        ["Excess Stock Items", excess_stock],
        ["Healthy Stock Items", healthy_stock],
        ["Total Customers", total_customers],
        ["VIP Customers", vip_customers],
        ["Inactive Customers", inactive_customers],
        ["Top Revenue Product", top_product],
        ["Top Revenue Store", top_store]
    ]

    report = pd.DataFrame(
        summary,
        columns=["KPI", "Value"]
    )

    # Save report
    output_path = REPORT_DIR / "executive_summary.csv"

    report.to_csv(output_path, index=False)

    # Display results
    print("\nEXECUTIVE BUSINESS PERFORMANCE")
    print("-" * 65)

    print(report.to_string(index=False))

    print("\n" + "=" * 65)
    print("EXECUTIVE SUMMARY GENERATED SUCCESSFULLY!")
    print("=" * 65)

    print(f"Report saved at: {output_path}")


if __name__ == "__main__":
    main()
