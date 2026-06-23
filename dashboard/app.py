"""
Auto-Ops Streamlit Dashboard
Simple monitoring UI for viewing error history, knowledge base, and live analysis.
"""

import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import streamlit as st
import pandas as pd
from datetime import datetime
from pipelines import discover_pipelines

# Page config
st.set_page_config(
    page_title="Auto-Ops Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00d2ff 0%, #3a7bd5 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .sub-header {
        color: #888;
        font-size: 1.1rem;
        margin-top: -10px;
        margin-bottom: 30px;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e1e2e, #2d2d44);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #3a3a5c;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


# ─── Initialize Components (cached) ─────────────────────────────
@st.cache_resource
def init_auto_ops():
    """Initialize Auto-Ops (cached to avoid re-init on every rerun)."""
    from auto_ops.client import AutoOps
    return AutoOps()


@st.cache_resource
def get_knowledge_manager():
    """Get the knowledge manager instance."""
    from knowledge.knowledge_manager import KnowledgeManager
    return KnowledgeManager()


# ─── Sidebar ─────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=64)
    st.markdown("## Auto-Ops")
    st.markdown("*AI-Powered Pipeline Observability*")
    st.divider()

    # Knowledge base stats
    try:
        km = get_knowledge_manager()
        stats = km.get_stats()
        st.metric("Knowledge Base Items", stats["total_entries"])
        if stats["categories"]:
            st.markdown("**Categories:**")
            for cat, count in stats["categories"].items():
                st.markdown(f"- `{cat}`: {count}")
    except Exception as e:
        st.warning(f"Could not load stats: {e}")

    st.divider()
    st.markdown("**Model:** `openai/gpt-oss-120b`")
    st.markdown("**Vector DB:** ChromaDB")
    st.markdown("**Embeddings:** MiniLM-L6-v2")


# ─── Main Content ────────────────────────────────────────────────
st.markdown('<p class="main-header">🔍 Auto-Ops Dashboard</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Autonomous Data Operations — AI-Powered Error Analysis</p>', unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3 = st.tabs(["🧪 Live Analysis", "📚 Knowledge Base", "📊 Pipeline Tester"])

# ─── Tab 1: Live Analysis ────────────────────────────────────────
with tab1:
    st.markdown("### Analyze an Error")
    st.markdown("Paste a pipeline error below and let Auto-Ops diagnose it.")

    col1, col2 = st.columns(2)
    with col1:
        pipeline_name = st.text_input("Pipeline Name", value="my_pipeline", key="live_pipeline")
        error_type = st.text_input("Error Type", value="ValueError", key="live_error_type")
    with col2:
        step_name = st.text_input("Step Name", value="transform", key="live_step")
        dataset_ref = st.text_input("Dataset/Table (optional)", value="", key="live_dataset")

    error_message = st.text_area(
        "Error Message",
        height=100,
        placeholder="e.g., could not convert string to float: '$1,234.56' when processing column 'price'",
        key="live_error_msg",
    )

    stack_trace = st.text_area(
        "Stack Trace (optional)",
        height=80,
        placeholder="Paste full stack trace here...",
        key="live_stack",
    )

    if st.button("🔍 Analyze Error", type="primary", use_container_width=True):
        if not error_message:
            st.warning("Please enter an error message.")
        else:
            with st.spinner("🤖 Auto-Ops is analyzing..."):
                try:
                    ops = init_auto_ops()
                    result = ops.analyze(
                        error_message=error_message,
                        error_type=error_type,
                        pipeline=pipeline_name,
                        step=step_name,
                        dataset=dataset_ref if dataset_ref else None,
                        stack_trace=stack_trace,
                        print_result=False,
                    )

                    # Display results
                    st.success("Analysis complete!")

                    # Root Cause
                    st.markdown("#### 🔎 Root Cause")
                    st.info(result.root_cause)

                    # Suggested Fix
                    st.markdown("#### ✅ Suggested Fix")
                    st.success(result.suggested_fix)

                    # Metrics
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Confidence", f"{result.confidence:.0%}")
                    col2.metric("Fix Type", result.fix_type.upper())
                    col3.metric("Similar Errors Found", len(result.similar_past_errors))

                    # Similar errors
                    if result.similar_past_errors:
                        st.markdown("#### 📚 Similar Past Errors")
                        for i, sim in enumerate(result.similar_past_errors, 1):
                            with st.expander(f"Similar Error #{i} (Score: {sim.similarity_score:.2f})"):
                                st.markdown(f"**Error:** {sim.error_text}")
                                st.markdown(f"**Fix:** {sim.fix_text}")

                except Exception as e:
                    st.error(f"Analysis failed: {e}")


# ─── Tab 2: Knowledge Base ───────────────────────────────────────
with tab2:
    st.markdown("### Knowledge Base Explorer")
    st.markdown("Browse and search the error-fix knowledge base.")

    # Search
    search_query = st.text_input(
        "🔍 Search for similar errors",
        placeholder="e.g., column not found, timeout, null constraint",
        key="kb_search",
    )

    if search_query:
        with st.spinner("Searching..."):
            try:
                km = get_knowledge_manager()
                results = km.search_similar(search_query, top_k=5)

                if results:
                    st.markdown(f"**Found {len(results)} similar entries:**")
                    for i, r in enumerate(results, 1):
                        with st.expander(f"#{i} — Score: {r['similarity_score']:.2f} | {r['error_text'][:80]}..."):
                            st.markdown(f"**Error:** {r['error_text']}")
                            st.markdown(f"**Fix:** {r['fix_text']}")
                            if r.get("metadata"):
                                st.json(r["metadata"])
                else:
                    st.info("No similar errors found.")
            except Exception as e:
                st.error(f"Search failed: {e}")

    st.divider()

    # All entries
    if st.button("📋 Show All Entries", key="kb_show_all"):
        try:
            km = get_knowledge_manager()
            entries = km.get_all_entries()

            if entries:
                df = pd.DataFrame([
                    {
                        "ID": e["id"],
                        "Error": e["error_text"][:100] + "..." if len(e["error_text"]) > 100 else e["error_text"],
                        "Fix": e["fix_text"][:100] + "..." if len(e["fix_text"]) > 100 else e["fix_text"],
                        "Category": e.get("metadata", {}).get("error_category", "N/A"),
                    }
                    for e in entries
                ])
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("Knowledge base is empty.")
        except Exception as e:
            st.error(f"Failed to load entries: {e}")

    st.divider()

    # Add new entry
    st.markdown("#### ➕ Add New Error-Fix Pair")
    with st.form("add_entry_form"):
        new_error = st.text_area("Error Description", key="new_error")
        new_fix = st.text_area("Fix / Solution", key="new_fix")
        new_category = st.selectbox("Category", ["sql", "data", "config", "api", "general"])

        if st.form_submit_button("Add to Knowledge Base"):
            if new_error and new_fix:
                try:
                    km = get_knowledge_manager()
                    km.add_error_fix(
                        error_text=new_error,
                        fix_text=new_fix,
                        metadata={
                            "error_text": new_error,
                            "fix_text": new_fix,
                            "error_category": new_category,
                            "source": "manual",
                        },
                    )
                    st.success("✅ Added to knowledge base!")
                    st.cache_resource.clear()
                except Exception as e:
                    st.error(f"Failed to add: {e}")
            else:
                st.warning("Please fill in both fields.")


# ─── Tab 3: Pipeline Tester ──────────────────────────────────────
with tab3:
    st.markdown("### Pipeline Failure Simulator")
    st.markdown("Select a pipeline and failure mode to test Auto-Ops.")

    # Dynamic Discovery
    discovered = discover_pipelines()
    
    # Create mapping of Name -> Key
    pipeline_map = {data["name"]: key for key, data in discovered.items()}
    
    pipeline_choice = st.selectbox(
        "Select Pipeline",
        list(pipeline_map.keys()) if pipeline_map else ["No pipelines found"],
        key="test_pipeline",
    )

    if pipeline_choice and pipeline_map:
        pipeline_key = pipeline_map[pipeline_choice]
        pipeline_data = discovered[pipeline_key]
        
        run_func = pipeline_data["run_func"]
        failure_modes = pipeline_data["failure_modes"]
        p_name = pipeline_data["name"]

        # (Removed failure mode selection)
        import random
        
        if st.button("🚀 Run Pipeline & Analyze", type="primary", use_container_width=True, key="test_run"):
            # Randomly select a failure mode from the available ones
            # We exclude "success" if you want it to always fail for the demo
            all_modes = list(failure_modes.keys())
            selected_mode = random.choice(all_modes)
            
            st.markdown(f"**Running:** `{pipeline_choice}` (An unknown error is about to occur...)")

            with st.spinner("Running pipeline..."):
                try:
                    run_func(failure_mode=selected_mode)
                    st.success("Pipeline completed without errors.")
                except Exception as e:
                    st.error(f"💥 **{type(e).__name__}:** {e}")

                    # Analyze
                    st.markdown("---")
                    with st.spinner("🤖 Auto-Ops is analyzing the error..."):
                        try:
                            ops = init_auto_ops()
                            result = ops.analyze(
                                error=e,
                                pipeline=p_name,
                                step=selected_mode,
                                print_result=False,
                            )

                            # Results
                            st.markdown("#### 🔎 Root Cause")
                            st.info(result.root_cause)

                            st.markdown("#### ✅ Suggested Fix")
                            st.success(result.suggested_fix)

                            col1, col2, col3 = st.columns(3)
                            col1.metric("Confidence", f"{result.confidence:.0%}")
                            col2.metric("Fix Type", result.fix_type.upper())
                            col3.metric("Similar Errors", len(result.similar_past_errors))

                            if result.similar_past_errors:
                                st.markdown("#### 📚 Similar Past Errors")
                                for i, sim in enumerate(result.similar_past_errors, 1):
                                    with st.expander(f"#{i} (Score: {sim.similarity_score:.2f})"):
                                        st.markdown(f"**Error:** {sim.error_text}")
                                        st.markdown(f"**Fix:** {sim.fix_text}")

                        except Exception as analysis_err:
                            st.error(f"Analysis failed: {analysis_err}")


# ─── Footer ──────────────────────────────────────────────────────
st.divider()
st.markdown(
    '<div style="text-align: center; color: #666;">'
    'Auto-Ops v0.1.0 — Autonomous Data Operations | Powered by Groq + ChromaDB'
    '</div>',
    unsafe_allow_html=True,
)
