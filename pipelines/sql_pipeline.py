from auto_ops import monitor
import sqlite3
import pandas as pd
import os
from auto_ops.utils import setup_logger

logger = setup_logger("pipeline.sql")

# Standard interface for dynamic discovery
PIPELINE_NAME = "SQL Report Pipeline"

FAILURE_MODES = {
    "syntax_error": "SQL syntax error — FORM instead of FROM (OperationalError)",
    "missing_column": "Reference non-existent column (OperationalError)",
    "division_by_zero": "Division by zero in aggregation (ZeroDivisionError)",
    "null_insert": "Insert NULL into NOT NULL column (IntegrityError)",
    "type_mismatch": "Wrong data type in SQL expression (OperationalError)",
}


def _setup_test_db(db_path: str = ":memory:") -> sqlite3.Connection:
    """Create and populate a test SQLite database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product_name TEXT,
            quantity INTEGER,
            unit_price REAL,
            order_date TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            region TEXT
        )
    """)

    # Insert sample data
    orders = [
        (1, 101, "Widget A", 10, 12.50, "2024-01-15"),
        (2, 102, "Widget B", 5, 25.00, "2024-02-20"),
        (3, 101, "Widget A", 0, 12.50, "2024-03-01"),
        (4, 103, "Widget C", 8, 30.00, "2024-03-10"),
        (5, 102, "Widget B", 3, 25.00, "2024-04-05"),
    ]

    customers = [
        (101, "Alice Corp", "alice@corp.com", "North"),
        (102, "Bob Inc", "bob@inc.com", "South"),
        (103, "Charlie LLC", "charlie@llc.com", "East"),
    ]

    cursor.executemany("INSERT OR REPLACE INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders)
    cursor.executemany("INSERT OR REPLACE INTO customers VALUES (?, ?, ?, ?)", customers)
    conn.commit()

    return conn


@monitor(pipeline=PIPELINE_NAME, step="report_query")
def run_pipeline(failure_mode: str = None):
    """
    Run the SQL report pipeline with optional failure injection.

    Args:
        failure_mode: Type of failure to inject:
            - "syntax_error": SQL syntax error (FORM instead of FROM)
            - "missing_column": Reference non-existent column
            - "division_by_zero": Division by zero in aggregation
            - "null_insert": Insert NULL into NOT NULL column
            - "type_mismatch": Wrong data type in query
            - None: Run successfully

    Returns:
        DataFrame report if successful, raises exception on failure.
    """
    logger.info(f"Starting SQL Report Pipeline | Failure mode: {failure_mode or 'none'}")

    conn = _setup_test_db()
    cursor = conn.cursor()

    # Step 1: Query
    logger.info("Step 1: Query — Running SQL queries...")
    if failure_mode == "syntax_error":
        cursor.execute("SELECT * FORM orders WHERE quantity > 0")

    if failure_mode == "missing_column":
        cursor.execute("SELECT order_id, revenue, discount FROM orders")

    # Step 2: Aggregate
    logger.info("Step 2: Aggregate — Running aggregations...")
    if failure_mode == "division_by_zero":
        cursor.execute("""
            SELECT product_name, 
                   SUM(unit_price * quantity) as total,
                   SUM(unit_price * quantity) / SUM(CASE WHEN quantity = 0 THEN 0 ELSE quantity END) as avg_price
            FROM orders 
            GROUP BY product_name
        """)
        # Force the division by zero
        results = cursor.fetchall()
        for row in results:
            _ = row[1] / 0  # Force ZeroDivisionError

    # Step 3: Join & Report
    logger.info("Step 3: Report — Generating report...")
    if failure_mode == "null_insert":
        cursor.execute("""
            INSERT INTO orders (order_id, customer_id, product_name, quantity, unit_price, order_date)
            VALUES (6, NULL, 'Widget D', 2, 15.00, '2024-05-01')
        """)

    if failure_mode == "type_mismatch":
        cursor.execute("""
            SELECT order_id, quantity + 'abc' as bad_calc FROM orders
        """)

    # Success path
    if failure_mode is None:
        query = """
            SELECT 
                c.name as customer,
                c.region,
                COUNT(o.order_id) as total_orders,
                SUM(o.quantity * o.unit_price) as total_revenue,
                AVG(o.unit_price) as avg_price
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            GROUP BY c.name, c.region
            ORDER BY total_revenue DESC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        logger.info(f"Pipeline complete | Report rows: {len(df)}")
        return df

    conn.close()


# End of pipeline
