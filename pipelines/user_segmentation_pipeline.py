"""
User Segmentation Pipeline
Simulates a real-world data science pipeline that segments users based on activity and CRM data.
This pipeline includes multi-step extraction, complex transformations, and realistic failure points.
"""

from auto_ops import monitor
import pandas as pd
import numpy as np
from auto_ops.utils import setup_logger
import time
import os

logger = setup_logger("pipeline.user_segmentation")

# Standard interface for dynamic discovery
PIPELINE_NAME = "User Segmentation AI Pipeline"

FAILURE_MODES = {
    "auth_failure": "CRM API Authentication failed (401 Unauthorized)",
    "schema_drift": "Missing 'last_login' column in activity logs (KeyError)",
    "data_drift": "Unexpected negative values in 'purchase_count' (ValueError)",
    "memory_error": "Processing batch exceeds available memory (MemoryError)",
    "zero_division": "Segmentation failed due to empty user cluster (ZeroDivisionError)",
}

def _simulate_network_delay(seconds=0.5):
    """Simulates network latency for realism."""
    time.sleep(seconds)

@monitor(pipeline=PIPELINE_NAME, step="segmentation_run")
def run_pipeline(failure_mode: str = None):
    """
    Run the user segmentation pipeline with optional failure injection.

    Args:
        failure_mode: Type of failure to inject. See FAILURE_MODES keys.
    
    Returns:
        pd.DataFrame: Segmented user data if successful.
    """
    logger.info(f"🚀 Starting {PIPELINE_NAME} | Mode: {failure_mode or 'Success'}")

    # Step 1: Extract CRM Data
    # ---------------------------------------------------------
    logger.info("Step 1: Extract — Fetching user profiles from CRM API...")
    _simulate_network_delay(0.8)
    
    if failure_mode == "auth_failure":
        logger.error("Authentication failed for Salesforce API")
        raise Exception(
            "HTTP 401 Unauthorized: Invalid API Key for CRM service 'Salesforce_API_v4'. "
            "The provided bearer token has expired or is invalid for the requested scope."
        )
    
    users = pd.DataFrame({
        "user_id": range(1000, 1050),
        "email": [f"user{i}@example.com" for i in range(50)],
        "account_tier": np.random.choice(["Free", "Pro", "Enterprise"], 50),
        "signup_date": pd.date_range("2023-01-01", periods=50)
    })
    logger.info(f"  Successfully fetched {len(users)} user profiles.")

    # Step 2: Extract Activity Logs from S3
    # ---------------------------------------------------------
    logger.info("Step 2: Extract — Reading activity logs from S3 (bucket: user-behavior-prod)...")
    _simulate_network_delay(0.5)
    
    if failure_mode == "schema_drift":
        # Simulate logs missing a critical column due to an upstream change
        logger.warning("Detected potential schema mismatch in S3 logs")
        logs = pd.DataFrame({
            "user_id": range(1000, 1050),
            "session_count": np.random.randint(1, 100, 50),
            "total_clicks": np.random.randint(10, 1000, 50),
            # "last_login" column was renamed to "last_active_at" in upstream, 
            # but our pipeline still expects "last_login"
            "last_active_at": pd.date_range("2024-01-01", periods=50)
        })
    else:
        logs = pd.DataFrame({
            "user_id": range(1000, 1050),
            "session_count": np.random.randint(1, 100, 50),
            "total_clicks": np.random.randint(10, 1000, 50),
            "last_login": pd.date_range("2024-01-01", periods=50),
            "purchase_count": np.random.randint(0, 20, 50)
        })
    logger.info("  Activity logs successfully loaded.")

    # Step 3: Transform & Data Quality Checks
    # ---------------------------------------------------------
    logger.info("Step 3: Transform — Merging and performing Data Quality checks...")
    
    if failure_mode == "data_drift":
        # Inject corrupted data into the purchase_count column
        logger.warning("Injecting test data for drift analysis")
        logs.loc[0, "purchase_count"] = -999 
    
    # Merge datasets
    merged = pd.merge(users, logs, on="user_id")
    
    # Data Quality Check: No negative purchases
    if "purchase_count" in merged.columns:
        negatives = merged[merged["purchase_count"] < 0]
        if not negatives.empty:
            logger.error(f"Found {len(negatives)} records with negative purchase_count")
            raise ValueError(
                f"Data Quality Check Failed: Negative values found in 'purchase_count' column. "
                f"Example User ID: {negatives.iloc[0]['user_id']}, Value: {negatives.iloc[0]['purchase_count']}. "
                "This usually indicates a bug in the upstream transaction processor."
            )

    if failure_mode == "schema_drift":
        # This will fail because 'last_login' is missing in the schema_drift scenario
        logger.info("Calculating days since last login...")
        merged["days_since_login"] = (pd.Timestamp.now() - merged["last_login"]).dt.days  # KeyError

    # Step 4: Machine Learning Inference (Segmentation)
    # ---------------------------------------------------------
    logger.info("Step 4: Analyze — Running user segmentation clustering algorithm...")
    _simulate_network_delay(1.2)
    
    if failure_mode == "memory_error":
        logger.error("Out of Memory while allocating covariance matrix")
        raise MemoryError(
            "Unable to allocate 12.4 GiB for clustering distance matrix. "
            "Available system memory: 2.1 GiB. Consider increasing worker memory or reducing batch size."
        )

    if failure_mode == "zero_division":
        # Simulate a bug in the custom clustering logic
        logger.info("Optimizing clusters...")
        active_users = merged[merged["session_count"] > 1000] # This will be empty
        logger.info(f"Found {len(active_users)} highly active users")
        
        # ZeroDivisionError occurs here
        cluster_density = len(merged) / len(active_users) 
    
    # Simulate successful clustering
    conditions = [
        (merged['purchase_count'] > 10),
        (merged['session_count'] > 50),
        (merged['account_tier'] == 'Enterprise')
    ]
    choices = ['Whale', 'Power User', 'VIP']
    merged['segment'] = np.select(conditions, choices, default='Casual')
    
    # Step 5: Load results to Data Warehouse
    # ---------------------------------------------------------
    logger.info("Step 5: Load — Syncing segments to Snowflake (schema: MARKETING_ANALYTICS)...")
    _simulate_network_delay(0.6)
    
    logger.info(f"✨ Pipeline execution successful! | Processed {len(merged)} users.")
    logger.info(f"   Segments generated: {merged['segment'].value_counts().to_dict()}")
    
    return merged

if __name__ == "__main__":
    # Test run
    try:
        run_pipeline()
    except Exception:
        pass
