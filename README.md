# RetailPulse – Business Sales & Inventory Intelligence System

## Project Overview

RetailPulse is a Python-based Business Intelligence and Analytics project designed to help retail businesses analyze sales performance, monitor inventory levels, understand customer purchasing behaviour, and generate actionable business recommendations.

The system automates the complete analytics workflow, from synthetic dataset generation and data validation to business reporting and visualization.

## Business Problem

Retail businesses manage large amounts of sales, inventory, product, store, and customer data. Without structured analysis, it can be difficult to:

- Identify high-performing products and stores.
- Understand revenue and profitability.
- Detect low-stock and excess-stock inventory.
- Identify valuable and inactive customers.
- Convert raw business data into actionable insights.

RetailPulse addresses these challenges through an integrated Python analytics pipeline.

## Project Objectives

- Generate and manage connected retail datasets.
- Validate and clean business data.
- Analyze sales, revenue, costs, and profitability.
- Monitor inventory performance.
- Segment customers using RFM-based analysis.
- Generate business recommendations.
- Create business charts and an executive summary.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations and dataset generation |
| Matplotlib | Business data visualization |
| Seaborn | Statistical visualization |
| CSV | Dataset and report storage |
| VS Code | Development environment |

## Project Architecture

```text
RetailPulse/
│
├── config/
├── data/
│   ├── raw/
│   ├── processed/
│   └── reports/
│       └── charts/
│
├── logs/
│
├── src/
│   ├── ingestion/
│   │   ├── generate_dataset.py
│   │   └── validate_data.py
│   │
│   ├── preprocessing/
│   │   └── clean_data.py
│   │
│   ├── analytics/
│   │   └── sales_analytics.py
│   │
│   ├── intelligence/
│   │   ├── inventory_intelligence.py
│   │   ├── customer_intelligence.py
│   │   └── business_recommendations.py
│   │
│   ├── visualization/
│   │   └── dashboard_charts.py
│   │
│   └── reporting/
│       └── executive_summary.py
│
├── tests/
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Key Features

### 1. Dataset Generation
- Generates five connected retail datasets.
- Creates products, customers, stores, sales, and inventory records.
- Uses reproducible random data generation.

### 2. Data Validation
- Checks missing values.
- Detects duplicate records and identifiers.
- Validates foreign-key relationships.
- Checks invalid quantities, prices, discounts, stock values, and dates.

### 3. Data Cleaning
- Removes duplicate records.
- Handles missing required values.
- Validates business references.
- Produces cleaned datasets for downstream analysis.

### 4. Sales and Profitability Analytics
- Calculates revenue, cost, gross profit, and profit margin.
- Analyzes product and category performance.
- Compares store performance.
- Analyzes monthly sales trends.
- Identifies top customers.

### 5. Inventory Intelligence
- Identifies low-stock products.
- Detects excess inventory.
- Estimates inventory coverage.
- Calculates recommended reorder quantities.
- Compares inventory across stores and categories.

### 6. Customer Intelligence
- Performs Recency, Frequency, and Monetary (RFM) analysis.
- Segments customers.
- Identifies VIP and inactive customers.
- Analyzes customer revenue by city.

### 7. Business Recommendations
Generates recommendations based on:
- Product performance.
- Inventory risks.
- Customer retention.
- Customer reactivation.
- Store performance.
- City-level customer revenue.

### 8. Business Visualization
Generates six business charts:
- Product revenue.
- Store performance.
- Monthly revenue.
- Category performance.
- Inventory status.
- Customer segmentation.

### 9. Executive Summary
Combines important business KPIs into a consolidated executive report.

## Dataset Information

The project generates synthetic retail data with the following records:

| Dataset | Records |
|---|---:|
| Products | 30 |
| Customers | 300 |
| Stores | 5 |
| Sales | 2,500 |
| Inventory | 150 |
| **Total** | **2,985** |

The datasets are generated for demonstration and portfolio purposes. They do not represent actual business transactions.

## Key Business Results

The current generated dataset produced the following illustrative results:

| KPI | Result |
|---|---:|
| Total Revenue | ₹8,95,41,195 |
| Total Cost | ₹3,73,89,550 |
| Gross Profit | ₹5,21,51,645 |
| Profit Margin | 58.24% |
| Total Orders | 2,500 |
| Units Sold | 7,461 |
| Average Order Value | ₹35,816.48 |
| Inventory Units | 7,692 |
| Inventory Value | ₹4,40,30,950 |
| Low-Stock Items | 27 |
| Excess-Stock Items | 58 |
| Healthy-Stock Items | 65 |
| VIP Customers | 44 |

### Important Business Insights

- TV was the highest-revenue product.
- Pune Store generated the highest store revenue.
- Hyderabad generated the highest customer revenue by city.
- 27 product-store combinations were classified as low stock.
- 58 product-store combinations were classified as excess stock.
- 44 customers were identified as VIP customers.
- 21 customers were identified as inactive by the customer intelligence analysis.

## Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Visual Studio Code.
- Python extension for VS Code.

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
cd RetailPulse
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Project

```bash
python main.py
```

The main pipeline automatically executes all nine modules in the required order.

## Generated Reports

Reports are saved in:

`data/reports/`

Important outputs include:

- data_quality_report.csv
- sales_details.csv
- product_performance.csv
- category_performance.csv
- store_performance.csv
- monthly_performance.csv
- inventory_details.csv
- low_stock_report.csv
- excess_stock_report.csv
- customer_rfm_report.csv
- customer_segment_report.csv
- business_recommendations.csv
- executive_summary.csv

Visualization files are saved in:

`data/reports/charts/`

## Pipeline Execution

The `main.py` script coordinates the complete workflow:

1. Dataset Generation
2. Data Validation
3. Data Cleaning
4. Sales Analytics
5. Inventory Intelligence
6. Customer Intelligence
7. Business Recommendations
8. Business Visualization
9. Executive Summary

The pipeline stops when a module fails and displays an execution summary.

## Assumptions and Limitations

- The project uses synthetic datasets.
- Data processing is batch-based using CSV files.
- Inventory classification uses rule-based assumptions.
- Customer segmentation uses rule-based RFM analysis.
- Recommendations are analytical suggestions, not automated business decisions.
- The current version is a portfolio MVP, not a deployed real-time retail platform.

## Future Enhancements

- Interactive Streamlit dashboard.
- SQL database integration.
- Real-time sales and inventory ingestion.
- Automated inventory forecasting.
- Advanced customer churn prediction.
- Machine learning-based demand forecasting.
- Automated email alerts for low-stock products.
- Unit and integration testing.

## Conclusion

RetailPulse demonstrates how Python can be used to build an end-to-end retail business intelligence workflow.

It integrates data generation, validation, preprocessing, sales analytics, inventory intelligence, customer segmentation, business recommendations, visualization, and executive reporting into one automated pipeline.

**Project Name:** RetailPulse – Business Sales & Inventory Intelligence System

**Project Type:** Python Business Intelligence and Data Analytics Portfolio Project