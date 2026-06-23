"""
Auto-Ops — Autonomous Data Operations
AI-powered observability agent for data pipeline error analysis.
"""

from auto_ops.models import ErrorEvent, AnalysisResult, SimilarError, ErrorFixPair
from auto_ops.client import AutoOps
from auto_ops.monitor import monitor

__all__ = [
    "AutoOps",
    "monitor",
    "ErrorEvent",
    "AnalysisResult",
    "SimilarError",
    "ErrorFixPair",
]

__version__ = "0.1.0"
