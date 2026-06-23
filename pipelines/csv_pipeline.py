"""
Simulated CSV ETL Pipeline
Reads CSV → Cleans → Transforms → Loads
Injects realistic failures for testing Auto-Ops.
"""

from auto_ops import monitor
import pandas as pd
import os
import config
from auto_ops.utils import setup_logger

logger = setup_logger("pipeline.csv")

# Standard interface for dynamic discovery
PIPELINE_NAME = "CSV ETL Pipeline"

FAILURE_MODES = {
    "missing_column": "Reference a column that doesn't exist (KeyError)",
    "bad_data_type": "Convert non-numeric string to float (ValueError)",
    "null_constraint": "Process data with unexpected NULLs (IntCastingNaNError)",
    "file_not_found": "Read a file that doesn't exist (FileNotFoundError)",
    "encoding_error": "Read with wrong encoding (UnicodeDecodeError)",
}


@monitor(pipeline=PIPELINE_NAME, step="etl_process")
def run_pipeline(failure_mode: str = None):
    """
    Run the CSV ETL pipeline with optional failure injection.

    Args:
        failure_mode: Type of failure to inject:
            - "missing_column": Reference a column that doesn't exist
            - "bad_data_type": Try to convert non-numeric string to float
            - "null_constraint": Process data with unexpected NULLs
            - "file_not_found": Try to read a file that doesn't exist
            - "encoding_error": Try to read with wrong encoding
            - None: Run successfully (no failure)

    Returns:
        DataFrame if successful, raises exception on failure.
    """
    logger.info(f"Starting CSV ETL Pipeline | Failure mode: {failure_mode or 'none'}")

    # Step 1: Extract (Read CSV)
    logger.info("Step 1: Extract — Reading CSV data...")
    if failure_mode == "file_not_found":
        df = pd.read_csv("data/input/nonexistent_file_2024.csv")
    else:
        # Create sample data in-memory
        df = pd.DataFrame({
            "order_id": [1, 2, 3, 4, 5],
            "customer_name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
            "product": ["Widget A", "Widget B", "Widget A", "Widget C", "Widget B"],
            "quantity": [10, 5, None, 8, 3],
            "price": ["$12.50", "$25.00", "$12.50", "N/A", "$25.00"],
            "order_date": ["2024-01-15", "2024-02-20", "2024-13-01", "2024-03-10", "2024-04-05"],
        })
    logger.info(f"  Extracted {len(df)} rows")

    # Step 2: Clean
    logger.info("Step 2: Clean — Cleaning data...")
    if failure_mode == "encoding_error":
        # Simulate reading a file with wrong encoding
        raise UnicodeDecodeError(
            "utf-8", b"\xff\xfe", 0, 1,
            "invalid start byte when reading sales_data.csv"
        )

    if failure_mode == "missing_column":
        # Try to access a column that doesn't exist
        df["revenue"] = df["total_amount"] * df["discount_rate"]

    # Step 3: Transform
    logger.info("Step 3: Transform — Transforming data...")
    if failure_mode == "bad_data_type":
        # Try to convert '$12.50' and 'N/A' directly to float
        df["price_numeric"] = df["price"].astype(float)

    if failure_mode == "null_constraint":
        # Try to use quantity without handling NULLs
        df["total"] = df["quantity"].astype(int) * 10

    # Step 4: Load (simulate)
    logger.info("Step 4: Load — Loading to destination...")
    if failure_mode is None:
        # Clean the data properly for a successful run
        df["price_numeric"] = df["price"].str.replace("$", "").str.replace(",", "")
        df.loc[df["price_numeric"] == "N/A", "price_numeric"] = "0"
        df["price_numeric"] = df["price_numeric"].astype(float)
        df["quantity"] = df["quantity"].fillna(0).astype(int)
        df["total"] = df["quantity"] * df["price_numeric"]

    logger.info(f"Pipeline complete | Rows processed: {len(df)}")
    return df


# End of pipeline
