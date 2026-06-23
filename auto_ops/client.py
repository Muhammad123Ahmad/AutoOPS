"""
AutoOps Client
The main user-facing class for interacting with the Auto-Ops agent.
"""

from auto_ops.models import ErrorEvent, AnalysisResult
from auto_ops.utils import extract_error_info, print_analysis_result, setup_logger
from agent.orchestrator import AgentOrchestrator

logger = setup_logger("auto_ops.client")


class AutoOps:
    """
    Main client for Auto-Ops — the user-facing API.

    Usage:
        ops = AutoOps()
        
        try:
            run_pipeline()
        except Exception as e:
            result = ops.analyze(
                error=e,
                pipeline="sales_etl",
                step="transform",
            )
            print(result.root_cause)
            print(result.suggested_fix)
    """

    def __init__(self):
        """Initialize the Auto-Ops client and underlying agent."""
        logger.info("Starting Auto-Ops client...")
        self._agent = AgentOrchestrator()
        logger.info("Auto-Ops client ready ✓")

    def analyze(
        self,
        error: Exception = None,
        pipeline: str = "unknown",
        step: str = "unknown",
        dataset: str = None,
        error_message: str = None,
        error_type: str = None,
        stack_trace: str = "",
        print_result: bool = True,
    ) -> AnalysisResult:
        """
        Analyze a pipeline error and get root cause + suggested fix.

        Args:
            error: The Python exception (if available).
            pipeline: Name of the pipeline.
            step: Name of the step where failure occurred.
            dataset: Dataset or table reference (optional).
            error_message: Error message string (if no exception object).
            error_type: Error type string (if no exception object).
            stack_trace: Stack trace string (if no exception object).
            print_result: Whether to print the result to console.

        Returns:
            AnalysisResult with root cause, fix, confidence, and similar errors.
        """
        # Extract error info from exception or use provided strings
        if error is not None:
            info = extract_error_info(error)
            error_message = error_message or info["error_message"]
            error_type = error_type or info["error_type"]
            stack_trace = stack_trace or info["stack_trace"]
        else:
            error_message = error_message or "Unknown error"
            error_type = error_type or "UnknownError"

        # Build the error event
        event = ErrorEvent(
            pipeline_name=pipeline,
            step_name=step,
            error_type=error_type,
            error_message=error_message,
            stack_trace=stack_trace,
            dataset_reference=dataset,
        )

        # Run the analysis
        result = self._agent.analyze(event)

        # Print if requested
        if print_result:
            print_analysis_result(result)

        return result

    def search_similar(self, error_text: str, top_k: int = 3) -> list:
        """Search the knowledge base for similar errors."""
        return self._agent.knowledge.search_similar(error_text, top_k)

    def get_knowledge_stats(self) -> dict:
        """Get statistics about the knowledge base."""
        return self._agent.knowledge.get_stats()
