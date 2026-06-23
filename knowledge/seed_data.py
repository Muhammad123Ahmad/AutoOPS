"""
Seed Data for the Knowledge Base
Pre-built error-fix pairs covering common data pipeline failures.
These are loaded into ChromaDB on first run to bootstrap the knowledge base.
"""

SEED_ERROR_FIX_PAIRS = [
    # ─── SQL Errors ─────────────────────────────────────────────
    {
        "error_text": "psycopg2.errors.UndefinedColumn: column 'revenue' does not exist in table 'sales_data'",
        "fix_text": "The column 'revenue' is missing from the table. Add it with: ALTER TABLE sales_data ADD COLUMN revenue NUMERIC; Or check for typos in the column name — it might be named 'total_revenue' or 'amount'.",
        "error_category": "sql",
        "pipeline_type": "etl",
        "tags": ["sql", "missing_column", "schema"],
    },
    {
        "error_text": "sqlalchemy.exc.ProgrammingError: (psycopg2.errors.SyntaxError) syntax error at or near 'FORM' LINE 1: SELECT * FORM users",
        "fix_text": "SQL syntax error: 'FORM' should be 'FROM'. Corrected query: SELECT * FROM users;",
        "error_category": "sql",
        "pipeline_type": "etl",
        "tags": ["sql", "syntax_error"],
    },
    {
        "error_text": "sqlite3.IntegrityError: NOT NULL constraint failed: orders.customer_id",
        "fix_text": "The 'customer_id' column has a NOT NULL constraint but received NULL values. Fix options: 1) Filter out rows with missing customer_id before insert: df = df.dropna(subset=['customer_id']). 2) Set a default value: df['customer_id'].fillna(0, inplace=True). 3) Alter the table to allow NULLs if appropriate.",
        "error_category": "sql",
        "pipeline_type": "etl",
        "tags": ["sql", "null_constraint", "integrity"],
    },
    {
        "error_text": "psycopg2.errors.DivisionByZero: division by zero in SQL query: SELECT total / quantity FROM order_summary",
        "fix_text": "Division by zero in SQL. Use NULLIF to prevent: SELECT total / NULLIF(quantity, 0) FROM order_summary; Or add a WHERE clause: WHERE quantity != 0",
        "error_category": "sql",
        "pipeline_type": "etl",
        "tags": ["sql", "division_by_zero"],
    },

    # ─── Data Type Errors ───────────────────────────────────────
    {
        "error_text": "ValueError: could not convert string to float: '$1,234.56' when processing column 'price'",
        "fix_text": "The 'price' column contains formatted strings with '$' and commas. Clean it before conversion: df['price'] = df['price'].str.replace('$', '').str.replace(',', '').astype(float)",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["data_type", "string_to_float", "cleaning"],
    },
    {
        "error_text": "pandas.errors.IntCastingNaNError: Cannot convert non-finite values (NA or inf) to integer when casting column 'quantity'",
        "fix_text": "Column 'quantity' contains NaN or inf values which can't be cast to int. Fix: 1) Fill NaN: df['quantity'] = df['quantity'].fillna(0).astype(int). 2) Or use nullable integer type: df['quantity'] = df['quantity'].astype('Int64')",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["data_type", "nan", "casting"],
    },
    {
        "error_text": "TypeError: unsupported operand type(s) for +: 'int' and 'str' in column concatenation",
        "fix_text": "Mixing int and str types in an operation. Convert to the same type first: df['combined'] = df['id'].astype(str) + '_' + df['name']",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["data_type", "type_mismatch"],
    },

    # ─── Missing Data / Key Errors ──────────────────────────────
    {
        "error_text": "KeyError: 'customer_email' — column not found in DataFrame",
        "fix_text": "Column 'customer_email' doesn't exist in the DataFrame. Check the actual column names with df.columns. Possible causes: 1) Column was renamed — check source schema. 2) Typo in column name. 3) Column was dropped in a previous step. Use df.columns.tolist() to debug.",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["key_error", "missing_column", "dataframe"],
    },
    {
        "error_text": "FileNotFoundError: [Errno 2] No such file or directory: 'data/input/sales_2024.csv'",
        "fix_text": "The input file 'sales_2024.csv' is missing. Check: 1) File path is correct (use absolute path or verify CWD). 2) File exists: os.path.exists('data/input/sales_2024.csv'). 3) File might not have been uploaded/generated yet from upstream.",
        "error_category": "config",
        "pipeline_type": "etl",
        "tags": ["file_not_found", "io_error"],
    },

    # ─── Connection / Timeout Errors ────────────────────────────
    {
        "error_text": "requests.exceptions.ConnectionError: HTTPSConnectionPool(host='api.example.com', port=443): Max retries exceeded",
        "fix_text": "API connection failed after max retries. Fix: 1) Check if the API is up. 2) Add retry logic with backoff: from tenacity import retry, wait_exponential; @retry(wait=wait_exponential(min=1, max=60), stop=stop_after_attempt(5)). 3) Check network/firewall settings.",
        "error_category": "config",
        "pipeline_type": "api",
        "tags": ["connection_error", "api", "retry"],
    },
    {
        "error_text": "requests.exceptions.ReadTimeout: HTTPSConnectionPool(host='api.example.com'): Read timed out (read timeout=30)",
        "fix_text": "API read timed out. Fix: 1) Increase timeout: requests.get(url, timeout=60). 2) Implement pagination if fetching large datasets. 3) Add retry with exponential backoff.",
        "error_category": "config",
        "pipeline_type": "api",
        "tags": ["timeout", "api"],
    },

    # ─── Pandas / Transform Errors ──────────────────────────────
    {
        "error_text": "pandas.errors.MergeError: No common columns to perform merge on. Merge options: left_on, right_on",
        "fix_text": "The two DataFrames have no common column names for merge. Specify columns explicitly: pd.merge(df1, df2, left_on='id', right_on='customer_id')",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["pandas", "merge", "join"],
    },
    {
        "error_text": "ValueError: Length of values (100) does not match length of index (150) during column assignment",
        "fix_text": "Trying to assign a Series of length 100 to a DataFrame with 150 rows. Ensure the Series aligns: 1) Check if a filter was applied that changed length. 2) Use df.loc[] for conditional assignment. 3) Reset index if needed: df = df.reset_index(drop=True).",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["pandas", "length_mismatch", "assignment"],
    },
    {
        "error_text": "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte when reading CSV",
        "fix_text": "CSV file is not UTF-8 encoded. Fix: 1) Try different encoding: pd.read_csv('file.csv', encoding='latin1'). 2) Or detect encoding: import chardet; with open('file.csv', 'rb') as f: chardet.detect(f.read()). Common alternatives: 'latin1', 'cp1252', 'iso-8859-1'.",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["encoding", "csv", "unicode"],
    },

    # ─── Memory / Performance Errors ────────────────────────────
    {
        "error_text": "MemoryError: Unable to allocate 4.00 GiB for an array with shape (536870912,) and data type float64",
        "fix_text": "DataFrame too large for memory. Fix: 1) Use chunked reading: pd.read_csv('large.csv', chunksize=10000). 2) Reduce dtypes: df = df.astype({'col': 'float32'}). 3) Process in batches. 4) Use dask for out-of-core computation: import dask.dataframe as dd; df = dd.read_csv('large.csv').",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["memory", "performance", "large_data"],
    },

    # ─── JSON / API Response Errors ─────────────────────────────
    {
        "error_text": "json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0) — empty response from API",
        "fix_text": "API returned empty or non-JSON response. Fix: 1) Check response status code first: if response.status_code != 200: handle_error(). 2) Check content type: response.headers['Content-Type']. 3) Log raw response: print(response.text[:500]). 4) API might be rate-limiting — add delay.",
        "error_category": "data",
        "pipeline_type": "api",
        "tags": ["json", "api", "parsing"],
    },
    {
        "error_text": "KeyError: 'data' when parsing API response — expected key not found in JSON response",
        "fix_text": "The API response structure changed or is different than expected. Fix: 1) Log full response: print(json.dumps(response.json(), indent=2)). 2) Use .get() for safe access: data = response.json().get('data', []). 3) Check API documentation for response schema changes.",
        "error_category": "data",
        "pipeline_type": "api",
        "tags": ["json", "api", "key_error"],
    },

    # ─── Date/Time Errors ───────────────────────────────────────
    {
        "error_text": "ValueError: time data '2024-13-01' does not match format '%Y-%m-%d' (month 13 is invalid)",
        "fix_text": "Invalid date — month 13 doesn't exist. The date format might be DD-MM-YYYY instead of YYYY-MM-DD. Fix: 1) Use dayfirst: pd.to_datetime(df['date'], dayfirst=True). 2) Or specify correct format: pd.to_datetime(df['date'], format='%Y-%d-%m'). 3) Use errors='coerce' to handle invalid dates: pd.to_datetime(df['date'], errors='coerce').",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["datetime", "parsing", "format"],
    },
    {
        "error_text": "OverflowError: Timestamp out of range for platform when converting '0001-01-01' to datetime",
        "fix_text": "Timestamp is outside the valid range (typically 1677-2262 for pandas). Fix: 1) Filter invalid dates: df = df[df['date'] > '1900-01-01']. 2) Use errors='coerce': pd.to_datetime(df['date'], errors='coerce'). 3) Replace sentinel dates: df['date'] = df['date'].replace('0001-01-01', pd.NaT).",
        "error_category": "data",
        "pipeline_type": "etl",
        "tags": ["datetime", "overflow", "timestamp"],
    },

    # ─── Permission / Config Errors ─────────────────────────────
    {
        "error_text": "PermissionError: [Errno 13] Permission denied: '/opt/data/output.csv' when writing results",
        "fix_text": "No write permission to the output directory. Fix: 1) Check permissions: ls -la /opt/data/. 2) Change output path to a writable directory. 3) Run with appropriate permissions. 4) Use os.makedirs(path, exist_ok=True) to ensure directory exists.",
        "error_category": "config",
        "pipeline_type": "etl",
        "tags": ["permission", "io_error", "config"],
    },
]


def get_seed_data() -> list:
    """Return the seed error-fix pairs as a list of dicts."""
    return SEED_ERROR_FIX_PAIRS
