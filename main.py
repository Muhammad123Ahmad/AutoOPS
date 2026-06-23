"""
Auto-Ops — Main Entry Point
Run this to demo the full system: simulate pipeline failures and analyze them.
"""

import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt

from auto_ops import AutoOps
from auto_ops.utils import print_analysis_result
from pipelines import discover_pipelines
import config

console = Console()

# Global discovered pipelines
DISCOVERED_PIPELINES = {}

def print_banner():
    """Print the Auto-Ops welcome banner."""
    banner = """
============================================================
              AUTO - OPS
   Autonomous Data Operations — AI Error Analysis
   Powered by Groq + ChromaDB + Sentence Transformers
============================================================
"""
    console.print(banner, style="bold cyan")


def show_menu():
    """Show the interactive menu."""
    global DISCOVERED_PIPELINES
    DISCOVERED_PIPELINES = discover_pipelines()
    
    console.print("\n[bold]Choose a pipeline to test:[/]\n")
    
    # Dynamically list discovered pipelines
    index = 1
    for mod_name, data in DISCOVERED_PIPELINES.items():
        console.print(f"  [cyan]{index}.[/] {data['name']}")
        index += 1
        
    console.print(f"  [cyan]{index}.[/] ✏️  Analyze Custom Error")
    console.print(f"  [cyan]{index + 1}.[/] 📚 View Knowledge Base Stats")
    console.print(f"  [cyan]{index + 2}.[/] 🚪 Exit")
    console.print()
    return index # Return the start index of the fixed options





def run_pipeline_test(pipeline_key: str, ops: AutoOps):
    """Run a pipeline with a random failure and analyze the error."""
    import random
    
    pipeline_data = DISCOVERED_PIPELINES[pipeline_key]
    pipeline_name = pipeline_data["name"]
    run_func = pipeline_data["run_func"]
    failure_modes = pipeline_data["failure_modes"]
    
    console.print(f"\n[bold cyan]── {pipeline_name} ──[/]")
    
    # Randomly select a failure mode
    all_modes = list(failure_modes.keys())
    selected_mode = random.choice(all_modes)
    
    console.print(f"\n[yellow]Running pipeline (injecting unknown failure)...[/]")

    try:
        run_func(failure_mode=selected_mode)
        console.print(Panel("[bold green]✅ Pipeline completed successfully![/]", border_style="green"))
    except Exception as e:
        console.print(f"\n[red]💥 Pipeline failed with: {type(e).__name__}: {e}[/]\n")
        console.print("[cyan]🔍 Auto-Ops is analyzing the error...[/]\n")

        # Analyze the error
        result = ops.analyze(
            error=e,
            pipeline=pipeline_name,
            step=selected_mode,
        )


def analyze_custom_error(ops: AutoOps):
    """Allow the user to input a custom error for analysis."""
    console.print("\n[bold cyan]── Custom Error Analysis ──[/]\n")

    error_type = Prompt.ask("Error type", default="ValueError")
    error_message = Prompt.ask("Error message")
    pipeline = Prompt.ask("Pipeline name", default="custom_pipeline")
    step = Prompt.ask("Step name", default="unknown_step")

    console.print("\n[cyan]🔍 Analyzing...[/]\n")

    result = ops.analyze(
        error_message=error_message,
        error_type=error_type,
        pipeline=pipeline,
        step=step,
    )


def main():
    """Main entry point — interactive demo."""
    print_banner()

    # Validate config
    try:
        config.validate_config()
    except EnvironmentError as e:
        console.print(f"[red]Configuration Error: {e}[/]")
        return

    # Initialize Auto-Ops
    console.print("[dim]Initializing Auto-Ops...[/]\n")
    ops = AutoOps()
    console.print("[green]✅ Auto-Ops is ready![/]")

    while True:
        custom_index = show_menu()
        num_pipelines = len(DISCOVERED_PIPELINES)
        
        # Build the valid choices list
        total_options = num_pipelines + 3
        choices = [str(i) for i in range(1, total_options + 1)]
        
        choice = IntPrompt.ask("Your choice", choices=choices, default="1")

        if choice <= num_pipelines:
            # Selected a dynamic pipeline
            pipeline_key = list(DISCOVERED_PIPELINES.keys())[choice - 1]
            run_pipeline_test(pipeline_key, ops)
        elif choice == custom_index:
            analyze_custom_error(ops)
        elif choice == custom_index + 1:
            stats = ops.get_knowledge_stats()
            console.print(Panel(
                f"[bold]Total entries:[/] {stats['total_entries']}\n"
                f"[bold]Categories:[/] {stats['categories']}",
                title="📚 Knowledge Base Stats",
                border_style="cyan",
            ))
        elif choice == custom_index + 2:
            console.print("\n[dim]Goodbye! 👋[/]")
            break


if __name__ == "__main__":
    main()
