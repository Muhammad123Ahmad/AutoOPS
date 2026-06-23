"""
Agent Orchestrator — The Brain
Coordinates the full error analysis pipeline:
  Error → Embed → Search → Prompt → LLM → Result
"""

from datetime import datetime
from agent.llm_provider import LLMProvider
from agent.prompt_templates import (
    SYSTEM_PROMPT,
    build_analysis_prompt,
    parse_llm_response,
)
from knowledge.knowledge_manager import KnowledgeManager
from auto_ops.models import ErrorEvent, AnalysisResult, SimilarError
from auto_ops.utils import setup_logger

logger = setup_logger("auto_ops.orchestrator")


class AgentOrchestrator:
    """
    The core Auto-Ops agent. Orchestrates:
    1. Error capture
    2. Knowledge base similarity search
    3. LLM-based root cause analysis
    4. Fix suggestion generation
    5. Knowledge base learning (store new error+fix)
    """

    def __init__(self):
        logger.info("Initializing Auto-Ops Agent...")
        
        # Initialize components
        self.llm = LLMProvider()
        self.knowledge = KnowledgeManager()

        # Seed knowledge base on first run
        seeded = self.knowledge.seed_if_empty()
        if seeded > 0:
            logger.info(f"Knowledge base bootstrapped with {seeded} error-fix pairs")

        logger.info("Auto-Ops Agent ready ✓")

    def analyze(self, error_event: ErrorEvent) -> AnalysisResult:
        """
        Analyze a pipeline error and return root cause + suggested fix.

        This is the main entry point for the agent.

        Args:
            error_event: Structured error event to analyze.

        Returns:
            AnalysisResult with root cause, fix, confidence, and similar errors.
        """
        logger.info(
            f"Analyzing error | Pipeline: {error_event.pipeline_name} | "
            f"Step: {error_event.step_name} | Type: {error_event.error_type}"
        )

        # Step 1: Search knowledge base for similar errors
        logger.info("Step 1: Searching knowledge base for similar errors...")
        error_text = error_event.to_text()
        similar_raw = self.knowledge.search_similar(error_text)

        similar_errors = [
            SimilarError(
                error_text=s["error_text"],
                fix_text=s["fix_text"],
                similarity_score=s["similarity_score"],
                metadata=s.get("metadata"),
            )
            for s in similar_raw
        ]

        logger.info(f"Found {len(similar_errors)} similar errors")

        # Step 2: Build the analysis prompt
        logger.info("Step 2: Building analysis prompt...")
        prompt = build_analysis_prompt(
            pipeline_name=error_event.pipeline_name,
            step_name=error_event.step_name,
            error_type=error_event.error_type,
            error_message=error_event.error_message,
            stack_trace=error_event.stack_trace,
            dataset_reference=error_event.dataset_reference,
            similar_errors=similar_errors,
        )

        # Step 3: Send to LLM
        logger.info("Step 3: Sending to LLM for analysis...")
        llm_response = self.llm.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
        )

        # Step 4: Parse the LLM response
        logger.info("Step 4: Parsing LLM response...")
        parsed = parse_llm_response(llm_response)

        # Step 5: Build the result
        result = AnalysisResult(
            error_id=error_event.error_id,
            timestamp=datetime.now(),
            pipeline_name=error_event.pipeline_name,
            step_name=error_event.step_name,
            original_error=f"{error_event.error_type}: {error_event.error_message}",
            root_cause=parsed["root_cause"],
            suggested_fix=parsed["suggested_fix"],
            confidence=parsed["confidence"],
            similar_past_errors=similar_errors,
            fix_type=parsed["fix_type"],
        )

        # Step 6: Learn — store this error+fix in knowledge base
        logger.info("Step 6: Storing new error+fix in knowledge base (learning)...")
        self.knowledge.add_error_fix(
            error_text=f"{error_event.error_type}: {error_event.error_message}",
            fix_text=parsed["suggested_fix"],
            metadata={
                "error_text": f"{error_event.error_type}: {error_event.error_message}",
                "fix_text": parsed["suggested_fix"],
                "pipeline_name": error_event.pipeline_name,
                "step_name": error_event.step_name,
                "error_category": parsed["fix_type"],
                "source": "auto_generated",
            },
        )

        logger.info("Analysis complete ✓")
        return result
