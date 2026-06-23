"""
Auto-Ops Data Models
Pydantic models for structured error events and analysis results.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ErrorSeverity(str, Enum):
    """Severity levels for pipeline errors."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorEvent(BaseModel):
    """
    Structured representation of a pipeline error.
    Captures all metadata needed for analysis.
    """
    error_id: str = Field(default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S%f"))
    timestamp: datetime = Field(default_factory=datetime.now)
    pipeline_name: str = Field(..., description="Name of the pipeline that failed")
    step_name: str = Field(..., description="Name of the step where failure occurred")
    error_type: str = Field(..., description="Type of error (e.g., ValueError, KeyError)")
    error_message: str = Field(..., description="The error message")
    stack_trace: str = Field(default="", description="Full stack trace")
    dataset_reference: Optional[str] = Field(default=None, description="Dataset or table involved")
    severity: ErrorSeverity = Field(default=ErrorSeverity.MEDIUM)
    additional_context: Optional[dict] = Field(default=None, description="Extra context metadata")

    def to_text(self) -> str:
        """Convert error event to a text representation for embedding."""
        parts = [
            f"Pipeline: {self.pipeline_name}",
            f"Step: {self.step_name}",
            f"Error Type: {self.error_type}",
            f"Error Message: {self.error_message}",
        ]
        if self.dataset_reference:
            parts.append(f"Dataset: {self.dataset_reference}")
        if self.stack_trace:
            parts.append(f"Stack Trace: {self.stack_trace[:500]}")
        return "\n".join(parts)


class SimilarError(BaseModel):
    """A historical error retrieved from the knowledge base."""
    error_text: str
    fix_text: str
    similarity_score: float
    metadata: Optional[dict] = None


class AnalysisResult(BaseModel):
    """
    The output of the Auto-Ops agent after analyzing an error.
    Contains root cause analysis and suggested fix.
    """
    error_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    pipeline_name: str
    step_name: str
    original_error: str
    root_cause: str = Field(..., description="Root cause analysis explanation")
    suggested_fix: str = Field(..., description="Recommended fix (code, SQL, or steps)")
    confidence: float = Field(default=0.0, description="Confidence score 0-1")
    similar_past_errors: List[SimilarError] = Field(default_factory=list)
    fix_type: str = Field(default="general", description="Type of fix: code, sql, config, general")
    
    def summary(self) -> str:
        """Return a formatted summary of the analysis."""
        lines = [
            "=" * 60,
            "🔍 AUTO-OPS ANALYSIS RESULT",
            "=" * 60,
            f"📌 Pipeline: {self.pipeline_name} → Step: {self.step_name}",
            f"⏰ Time: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "❌ ORIGINAL ERROR:",
            f"   {self.original_error}",
            "",
            "🔎 ROOT CAUSE:",
            f"   {self.root_cause}",
            "",
            "✅ SUGGESTED FIX:",
            f"   {self.suggested_fix}",
            "",
            f"📊 Confidence: {self.confidence:.0%}",
            f"📚 Similar past errors found: {len(self.similar_past_errors)}",
            "=" * 60,
        ]
        return "\n".join(lines)


class ErrorFixPair(BaseModel):
    """A known error-fix pair for seeding the knowledge base."""
    error_text: str = Field(..., description="Description of the error")
    fix_text: str = Field(..., description="How to fix this error")
    pipeline_type: Optional[str] = Field(default=None, description="Type of pipeline")
    error_category: Optional[str] = Field(default=None, description="Category: sql, data, config, etc.")
    tags: List[str] = Field(default_factory=list)
