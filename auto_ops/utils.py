"""
Auto-Ops Utilities
Helper functions for formatting, logging, and common operations.
"""

import traceback
import logging
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# Rich console for beautiful output
console = Console()

# Logger setup
def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """Set up a logger with consistent formatting."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger


def extract_error_info(exception: Exception) -> dict:
    """
    Extract structured information from a Python exception.
    Returns a dict with error_type, error_message, and stack_trace.
    """
    return {
        "error_type": type(exception).__name__,
        "error_message": str(exception),
        "stack_trace": traceback.format_exc(),
    }


def print_analysis_result(result) -> None:
    """Print an AnalysisResult using rich formatting."""
    console.print()
    
    # Header
    console.print(Panel(
        f"[bold cyan]Pipeline:[/] {result.pipeline_name} → [bold cyan]Step:[/] {result.step_name}\n"
        f"[dim]Time: {result.timestamp.strftime('%Y-%m-%d %H:%M:%S')}[/]",
        title="🔍 [bold]AUTO-OPS ANALYSIS[/]",
        border_style="cyan",
    ))
    
    # Original Error
    console.print(Panel(
        f"[red]{result.original_error}[/]",
        title="❌ Original Error",
        border_style="red",
    ))
    
    # Root Cause
    console.print(Panel(
        f"[yellow]{result.root_cause}[/]",
        title="🔎 Root Cause",
        border_style="yellow",
    ))
    
    # Suggested Fix
    console.print(Panel(
        f"[green]{result.suggested_fix}[/]",
        title="✅ Suggested Fix",
        border_style="green",
    ))
    
    # Metadata
    console.print(
        f"  📊 Confidence: [bold]{result.confidence:.0%}[/]  |  "
        f"📚 Similar errors found: [bold]{len(result.similar_past_errors)}[/]"
    )
    
    # Similar errors
    if result.similar_past_errors:
        console.print("\n  [dim]── Similar Past Errors ──[/]")
        for i, sim in enumerate(result.similar_past_errors, 1):
            console.print(f"  [dim]{i}. (Score: {sim.similarity_score:.2f}) {sim.error_text[:80]}...[/]")
    
    console.print()


def format_timestamp(dt: datetime = None) -> str:
    """Format a datetime for display."""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")
