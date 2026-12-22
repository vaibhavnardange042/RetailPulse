
from pathlib import Path
import pandas as pd

# ============================================================
# RETAILPULSE - BUSINESS RECOMMENDATIONS ENGINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
REPORT_DIR = BASE_DIR / "data" / "reports"

print("=" * 65)
print("RETAILPULSE BUSINESS RECOMMENDATIONS ENGINE")
print("=" * 65)


# ============================================================
# LOAD REPORT FUNCTION
# ============================================================

def load_report(filename):

    file_path = REPORT_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required report not found: {file_path}\n"
            "Please run the earlier analytics modules first."
        )

    return pd.read_csv(file_path)


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():

    print("\nLoading business analytics reports...")

    # Load all reports

    product = load_report("product_performance.csv")
    store = load_report("store_performance.csv")
    low_stock = load_report("low_stock_report.csv")
    excess_stock = load_report("excess_stock_report.csv")
    customers = load_report("customer_segment_report.csv")
    inactive = load_report("inactive_customers_report.csv")
    city = load_report("city_performance_report.csv")

    recommendations = []

    # ========================================================
    # 1. PRODUCT PERFORMANCE
    # ========================================================

    if not product.empty:

        required = {"product_name", "total_revenue"}

        if required.issubset(product.columns):

            top_product = product.sort_values(
                "total_revenue",
                ascending=False
            ).iloc[0]

            recommendations.append({
                "area": "PRODUCT PERFORMANCE",
                "priority": "HIGH",
                "finding": (
                    f"{top_product['product_name']} is the "
                    "highest-revenue product."
                ),
                "recommended_action": (
                    "Maintain sufficient inventory, monitor demand "
                    "and evaluate opportunities to increase sales."
                )
            })

    # ========================================================
    # 2. INVENTORY MANAGEMENT
    # ========================================================

    if not low_stock.empty:

        recommendations.append({
            "area": "INVENTORY MANAGEMENT",
            "priority": "CRITICAL",
            "finding": (
                f"{len(low_stock)} product-store combinations "
                "are classified as low stock."
            ),
            "recommended_action": (
                "Review reorder quantities and replenish priority "
                "products to reduce stockout risk."
            )
        })

    else:

        recommendations.append({
            "area": "INVENTORY MANAGEMENT",
            "priority": "LOW",
            "finding": "No low-stock items identified.",
            "recommended_action": (
                "Continue monitoring inventory levels and demand."
            )
        })

    # ========================================================
    # 3. EXCESS INVENTORY
    # ========================================================

    if not excess_stock.empty:

        recommendations.append({
            "area": "EXCESS INVENTORY",
            "priority": "MEDIUM",
            "finding": (
                f"{len(excess_stock)} product-store combinations "
                "are classified as excess stock."
            ),
            "recommended_action": (
                "Review slow-moving products and consider "
                "promotional offers or stock transfers."
            )
        })

    # ========================================================
    # 4. CUSTOMER RETENTION
    # ========================================================

    if (
        not customers.empty
        and "customer_category" in customers.columns
    ):

        vip_count = customers.loc[
            customers["customer_category"] == "VIP CUSTOMER",
            "customer_count"
        ].sum()

        recommendations.append({
            "area": "CUSTOMER RETENTION",
            "priority": "HIGH",
            "finding": f"{vip_count} VIP customers identified.",
            "recommended_action": (
                "Introduce loyalty rewards, personalized offers "
                "and priority customer support."
            )
        })

    # ========================================================
    # 5. CUSTOMER REACTIVATION
    # ========================================================

    if not inactive.empty:

        recommendations.append({
            "area": "CUSTOMER REACTIVATION",
            "priority": "MEDIUM",
            "finding": (
                f"{len(inactive)} inactive customers identified."
            ),
            "recommended_action": (
                "Launch targeted win-back campaigns and monitor "
                "repeat purchases."
            )
        })

    # ========================================================
    # 6. STORE PERFORMANCE
    # ========================================================

    if not store.empty:

        required = {"store_name", "revenue"}

        if required.issubset(store.columns):

            top_store = store.sort_values(
                "revenue",
                ascending=False
            ).iloc[0]

            recommendations.append({
                "area": "STORE PERFORMANCE",
                "priority": "HIGH",
                "finding": (
                    f"{top_store['store_name']} is the "
                    "highest-revenue store."
                ),
                "recommended_action": (
                    "Study its sales practices and identify "
                    "successful strategies other stores can adopt."
                )
            })

    # ========================================================
    # 7. CITY PERFORMANCE
    # ========================================================

    if not city.empty:

        required = {"city", "total_revenue"}

        if required.issubset(city.columns):

            top_city = city.sort_values(
                "total_revenue",
                ascending=False
            ).iloc[0]

            recommendations.append({
                "area": "CITY PERFORMANCE",
                "priority": "HIGH",
                "finding": (
                    f"{top_city['city']} has the highest "
                    "customer revenue."
                ),
                "recommended_action": (
                    "Evaluate opportunities to expand customer "
                    "engagement and sales activity in this market."
                )
            })

    # ========================================================
    # 8. CREATE RECOMMENDATION REPORT
    # ========================================================

    recommendation_df = pd.DataFrame(recommendations)

    output_path = (
        REPORT_DIR / "business_recommendations.csv"
    )

    recommendation_df.to_csv(
        output_path,
        index=False
    )

    # ========================================================
    # 9. DISPLAY RECOMMENDATIONS
    # ========================================================

    print("\n" + "=" * 65)
    print("BUSINESS RECOMMENDATIONS")
    print("=" * 65)

    for index, row in recommendation_df.iterrows():

        print(f"\n{index + 1}. {row['area']}")
        print(f"   Priority : {row['priority']}")
        print(f"   Finding  : {row['finding']}")
        print(f"   Action   : {row['recommended_action']}")

    # ========================================================
    # 10. COMPLETION
    # ========================================================

    print("\n" + "=" * 65)
    print("BUSINESS RECOMMENDATIONS COMPLETED!")
    print("=" * 65)

    print(f"Total recommendations: {len(recommendation_df)}")
    print(f"Report saved at: {output_path}")


# ============================================================
# EXECUTION
# ============================================================

if __name__ == "__main__":
    main()
