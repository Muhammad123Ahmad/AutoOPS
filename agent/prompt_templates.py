"""
Prompt Templates for Auto-Ops Agent
Carefully engineered prompts for error analysis and fix suggestion.
"""


SYSTEM_PROMPT = """You are Auto-Ops, an expert AI agent specialized in diagnosing data pipeline failures.

Your role:
1. Analyze pipeline errors and identify the ROOT CAUSE
2. Suggest a concrete, actionable FIX (code, SQL, or configuration)
3. Explain your reasoning clearly

Rules:
- Be specific and technical — avoid vague responses
- If you suggest code, provide complete, runnable snippets
- Consider the pipeline context (name, step, dataset) in your analysis
- If similar past errors are provided, use them to improve your analysis
- Always structure your response in the exact format requested"""


ERROR_ANALYSIS_PROMPT = """## Pipeline Error to Analyze

**Pipeline:** {pipeline_name}
**Step:** {step_name}
**Error Type:** {error_type}
**Error Message:** {error_message}
{stack_trace_section}
{dataset_section}

{similar_errors_section}

## Your Task

Analyze this error and respond in the following EXACT format:

ROOT CAUSE:
[Explain why this error occurred — be specific and technical]

SUGGESTED FIX:
[Provide the exact fix — include code/SQL if applicable]

FIX TYPE:
[One of: code, sql, config, data, general]

CONFIDENCE:
[A number between 0.0 and 1.0 indicating your confidence in this fix]"""


SIMILAR_ERRORS_TEMPLATE = """## Similar Past Errors (from knowledge base)

{entries}

Use these similar past cases to inform your analysis. If a past fix is relevant, adapt it to the current error."""


SIMILAR_ERROR_ENTRY = """### Past Error #{index} (Similarity: {score:.2f})
**Error:** {error_text}
**Fix Applied:** {fix_text}
"""


def build_analysis_prompt(
    pipeline_name: str,
    step_name: str,
    error_type: str,
    error_message: str,
    stack_trace: str = "",
    dataset_reference: str = None,
    similar_errors: list = None,
) -> str:
    """
    Build the full analysis prompt with all context injected.
    
    Args:
        pipeline_name: Name of the failed pipeline
        step_name: Step where the failure occurred
        error_type: Python exception type
        error_message: The error message
        stack_trace: Full stack trace (optional)
        dataset_reference: Dataset or table involved (optional)
        similar_errors: List of SimilarError objects from knowledge base
    
    Returns:
        Fully formatted prompt string
    """
    # Stack trace section
    stack_trace_section = ""
    if stack_trace:
        # Truncate very long stack traces
        truncated = stack_trace[:1000] if len(stack_trace) > 1000 else stack_trace
        stack_trace_section = f"**Stack Trace:**\n```\n{truncated}\n```"

    # Dataset section
    dataset_section = ""
    if dataset_reference:
        dataset_section = f"**Dataset/Table:** {dataset_reference}"

    # Similar errors section
    similar_errors_section = ""
    if similar_errors and len(similar_errors) > 0:
        entries = ""
        for i, sim in enumerate(similar_errors, 1):
            entries += SIMILAR_ERROR_ENTRY.format(
                index=i,
                score=sim.similarity_score,
                error_text=sim.error_text,
                fix_text=sim.fix_text,
            )
        similar_errors_section = SIMILAR_ERRORS_TEMPLATE.format(entries=entries)

    return ERROR_ANALYSIS_PROMPT.format(
        pipeline_name=pipeline_name,
        step_name=step_name,
        error_type=error_type,
        error_message=error_message,
        stack_trace_section=stack_trace_section,
        dataset_section=dataset_section,
        similar_errors_section=similar_errors_section,
    )


def parse_llm_response(response_text: str) -> dict:
    """
    Parse the structured LLM response into a dictionary.
    
    Expected format:
        ROOT CAUSE: ...
        SUGGESTED FIX: ...
        FIX TYPE: ...
        CONFIDENCE: ...
    
    Returns:
        dict with keys: root_cause, suggested_fix, fix_type, confidence
    """
    result = {
        "root_cause": "",
        "suggested_fix": "",
        "fix_type": "general",
        "confidence": 0.5,
    }

    current_section = None
    current_content = []

    for line in response_text.split("\n"):
        stripped = line.strip()
        upper = stripped.upper()

        if upper.startswith("ROOT CAUSE:"):
            # Save previous section
            if current_section:
                result[current_section] = "\n".join(current_content).strip()
            current_section = "root_cause"
            # Get content after the label
            content_after = stripped[len("ROOT CAUSE:"):].strip()
            current_content = [content_after] if content_after else []

        elif upper.startswith("SUGGESTED FIX:"):
            if current_section:
                result[current_section] = "\n".join(current_content).strip()
            current_section = "suggested_fix"
            content_after = stripped[len("SUGGESTED FIX:"):].strip()
            current_content = [content_after] if content_after else []

        elif upper.startswith("FIX TYPE:"):
            if current_section:
                result[current_section] = "\n".join(current_content).strip()
            current_section = "fix_type"
            content_after = stripped[len("FIX TYPE:"):].strip()
            current_content = [content_after] if content_after else []

        elif upper.startswith("CONFIDENCE:"):
            if current_section:
                result[current_section] = "\n".join(current_content).strip()
            current_section = "confidence"
            content_after = stripped[len("CONFIDENCE:"):].strip()
            current_content = [content_after] if content_after else []

        else:
            if current_section:
                current_content.append(line)

    # Save last section
    if current_section:
        result[current_section] = "\n".join(current_content).strip()

    # Parse confidence as float
    try:
        conf_str = str(result["confidence"]).strip()
        result["confidence"] = float(conf_str)
        result["confidence"] = max(0.0, min(1.0, result["confidence"]))
    except (ValueError, TypeError):
        result["confidence"] = 0.5

    # Clean fix_type
    result["fix_type"] = result["fix_type"].lower().strip()
    if result["fix_type"] not in ("code", "sql", "config", "data", "general"):
        result["fix_type"] = "general"

    return result
