from auto_ops import monitor
import json
from auto_ops.utils import setup_logger

logger = setup_logger("pipeline.api")

# Standard interface for dynamic discovery
PIPELINE_NAME = "API Data Pipeline"

FAILURE_MODES = {
    "connection_error": "API connection failure (ConnectionError)",
    "timeout": "API read timeout (TimeoutError)",
    "empty_response": "Empty API response (JSONDecodeError)",
    "key_error": "Unexpected JSON structure (KeyError)",
    "rate_limit": "API rate limit exceeded (HTTP 429)",
}

# Simulated API responses
MOCK_RESPONSES = {
    "success": {
        "status": 200,
        "data": [
            {"id": 1, "name": "Product A", "price": 29.99, "stock": 150},
            {"id": 2, "name": "Product B", "price": 49.99, "stock": 75},
            {"id": 3, "name": "Product C", "price": 19.99, "stock": 200},
        ]
    },
    "empty": {
        "status": 200,
        "data": []
    },
    "error_response": {
        "status": 500,
        "error": "Internal Server Error"
    },
    "malformed": "this is not json {{{",
}


@monitor(pipeline=PIPELINE_NAME, step="api_fetch")
def run_pipeline(failure_mode: str = None):
    """
    Run the API data pipeline with optional failure injection.

    Args:
        failure_mode: Type of failure to inject:
            - "connection_error": Simulate API connection failure
            - "timeout": Simulate API read timeout
            - "empty_response": Simulate empty/null JSON response
            - "key_error": Simulate unexpected JSON structure
            - "rate_limit": Simulate API rate limiting
            - None: Run successfully

    Returns:
        Processed data if successful, raises exception on failure.
    """
    logger.info(f"Starting API Data Pipeline | Failure mode: {failure_mode or 'none'}")

    # Step 1: Fetch data from API
    logger.info("Step 1: Fetch — Calling external API...")
    if failure_mode == "connection_error":
        raise ConnectionError(
            "HTTPSConnectionPool(host='api.datavendor.com', port=443): "
            "Max retries exceeded with url: /v2/products "
            "(Caused by NewConnectionError: Failed to establish a new connection: "
            "[Errno 11001] getaddrinfo failed)"
        )

    if failure_mode == "timeout":
        raise TimeoutError(
            "HTTPSConnectionPool(host='api.datavendor.com'): "
            "Read timed out. (read timeout=30)"
        )

    if failure_mode == "rate_limit":
        raise Exception(
            "HTTP 429 Too Many Requests: Rate limit exceeded. "
            "Retry after 60 seconds. Current limit: 100 requests/minute."
        )

    # Simulate getting a response
    if failure_mode == "empty_response":
        response_text = ""
    else:
        response = MOCK_RESPONSES.get("success")

    # Step 2: Parse response
    logger.info("Step 2: Parse — Parsing API response...")
    if failure_mode == "empty_response":
        # This will fail because response_text is empty
        data = json.loads(response_text)  # JSONDecodeError

    if failure_mode == "key_error":
        # Simulate unexpected JSON structure
        response = {"status": 200, "results": [{"item": "A"}]}  # 'data' key missing
        products = response["data"]  # KeyError: 'data'

    # Step 3: Transform
    logger.info("Step 3: Transform — Processing data...")
    if failure_mode is None:
        products = response["data"]
        processed = []
        for product in products:
            processed.append({
                "id": product["id"],
                "name": product["name"].upper(),
                "price_with_tax": round(product["price"] * 1.1, 2),
                "in_stock": product["stock"] > 0,
            })

    # Step 4: Save
    logger.info("Step 4: Save — Saving processed data...")
    if failure_mode is None:
        logger.info(f"Pipeline complete | Records processed: {len(processed)}")
        return processed

    return None


# End of pipeline
