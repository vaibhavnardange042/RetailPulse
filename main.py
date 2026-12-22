
from pathlib import Path
import subprocess
import sys
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

def run_pipeline():

    scripts = [
        ("DATASET GENERATION",
         "src/ingestion/generate_dataset.py"),

        ("DATA VALIDATION",
         "src/ingestion/validate_data.py"),

        ("DATA CLEANING",
         "src/preprocessing/clean_data.py"),

        ("SALES ANALYTICS",
         "src/analytics/sales_analytics.py"),

        ("INVENTORY INTELLIGENCE",
         "src/intelligence/inventory_intelligence.py"),

        ("CUSTOMER INTELLIGENCE",
         "src/intelligence/customer_intelligence.py"),

        ("BUSINESS RECOMMENDATIONS",
         "src/intelligence/business_recommendations.py"),

        ("BUSINESS VISUALIZATION",
         "src/visualization/dashboard_charts.py"),

        ("EXECUTIVE SUMMARY",
         "src/reporting/executive_summary.py")
    ]

    start_time = datetime.now()

    print("=" * 70)
    print("RETAILPULSE - BUSINESS INTELLIGENCE SYSTEM")
    print("=" * 70)

    successful_modules = []
    failed_module = None

    for module_name, script in scripts:

        script_path = BASE_DIR / script

        print("\n" + "=" * 70)
        print(f"RUNNING: {module_name}")
        print("=" * 70)

        if not script_path.exists():
            print(f"ERROR: Script not found: {script_path}")
            failed_module = module_name
            break

        try:
            subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(BASE_DIR),
                check=True
            )

            successful_modules.append(module_name)
            print(f"\nSUCCESS: {module_name}")

        except subprocess.CalledProcessError as error:
            print(f"\nFAILED: {module_name}")
            print(f"Exit code: {error.returncode}")
            failed_module = module_name
            break

    duration = datetime.now() - start_time

    print("\n" + "=" * 70)
    print("RETAILPULSE PIPELINE SUMMARY")
    print("=" * 70)

    print(f"Successful modules: {len(successful_modules)}")
    print(f"Failed module: {failed_module or 'None'}")
    print(f"Execution time: {duration}")

    if failed_module is None:
        print("\nALL PIPELINE MODULES COMPLETED SUCCESSFULLY!")
        print("Business reports and charts are ready.")
    else:
        print("\nPIPELINE STOPPED DUE TO AN ERROR.")

    print("=" * 70)

    return failed_module is None


if __name__ == "__main__":

    if not run_pipeline():
        sys.exit(1)
