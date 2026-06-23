"""
Monitor Decorator & Context Manager
Convenient ways to wrap pipeline code with Auto-Ops error monitoring.
"""

import functools
from auto_ops.utils import extract_error_info, setup_logger

logger = setup_logger("auto_ops.monitor")

# Lazy-loaded agent to avoid circular imports
_agent_instance = None


def _get_agent():
    """Lazy-load the AutoOps client."""
    global _agent_instance
    if _agent_instance is None:
        from auto_ops.client import AutoOps
        _agent_instance = AutoOps()
    return _agent_instance


def monitor(pipeline: str = "unknown", step: str = "unknown", dataset: str = None):
    """
    Decorator to monitor a function for pipeline errors.

    Usage:
        @monitor(pipeline="sales_etl", step="transform")
        def transform_sales_data(df):
            df["revenue"] = df["quantity"] * df["price"]
            return df

    If the decorated function raises an exception, Auto-Ops will
    automatically analyze it and print the root cause + suggested fix.
    The original exception is re-raised after analysis.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.info(
                    f"Error caught by @monitor | Pipeline: {pipeline} | "
                    f"Step: {step} | Error: {type(e).__name__}: {e}"
                )
                ops = _get_agent()
                ops.analyze(
                    error=e,
                    pipeline=pipeline,
                    step=step,
                    dataset=dataset,
                )
                raise  # Re-raise the original exception
        return wrapper
    return decorator


class track:
    """
    Context manager for monitoring a pipeline step.

    Usage:
        ops = AutoOps()
        with track(pipeline="sales_etl", step="load"):
            load_data_to_warehouse(df)

    If an exception occurs inside the with block, Auto-Ops will
    automatically analyze it. The exception is re-raised after analysis.
    """

    def __init__(self, pipeline: str = "unknown", step: str = "unknown", dataset: str = None):
        self.pipeline = pipeline
        self.step = step
        self.dataset = dataset

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            logger.info(
                f"Error caught by track() | Pipeline: {self.pipeline} | "
                f"Step: {self.step} | Error: {exc_type.__name__}: {exc_val}"
            )
            ops = _get_agent()
            ops.analyze(
                error=exc_val,
                pipeline=self.pipeline,
                step=self.step,
                dataset=self.dataset,
            )
            return False  # Re-raise the exception
