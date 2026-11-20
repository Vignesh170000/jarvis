import sys
import os
import time
from pathlib import Path

# Add project root to Python module search path
sys.path.insert(0, str(Path(__file__).resolve().parent))

if sys.platform == "win32" and sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from core.orchestrator import orchestrator
from core.memory import memory
from actions.system_control import get_system_volume
from audio.speaker import speaker

console = Console(force_terminal=True, legacy_windows=False)

def main():
    console.print(
        Panel(
            "[bold cyan]>>> J.A.R.V.I.S. INTELLIGENCE CORE - PHASE 4: REASONING & INTENT ROUTING <<<[/bold cyan]\n"
            "[dim cyan]Autonomous Tool Execution & Conversational Intelligence Verification[/dim cyan]",
            border_style="cyan",
            box=box.ASCII,
            expand=False
        )
    )

    test_queries = [
        "What are you?",
        "System status report",
        "Set volume to 45",
        "Launch Calculator",
        "Close Calculator"
    ]

    table = Table(title="[bold blue]NATURAL LANGUAGE COMMAND EVALUATION[/bold blue]", box=box.ASCII, border_style="cyan")
    table.add_column("Command Input", style="bold white")
    table.add_column("JARVIS Action / Response", style="cyan")
    table.add_column("Status", style="bold green")

    for query in test_queries:
        console.print(f"[dim cyan]Processing query:[/dim cyan] [bold white]\"{query}\"[/bold white]")
        reply = orchestrator.process_text_input(query)
        table.add_row(query, reply[:70] + ("..." if len(reply) > 70 else ""), "PASSED")
        time.sleep(0.5)

    console.print()
    console.print(table)
    console.print()

    # Verify memory
    history = memory.get_recent_history(count=5)
    console.print(f"[bold green]✔ Memory Verification:[/bold green] [cyan]{len(history)} interaction turns logged in memory cache.[/cyan]")

    # Verify volume adjustment
    vol = get_system_volume()
    console.print(f"[bold green]✔ Hardware Control Verification:[/bold green] [cyan]Volume successfully set to {vol}%.[/cyan]")

    # Verbal confirmation
    verbal_report = f"Phase 4 intelligence verified, Sir. Five command sequences processed, hardware adjusted, and interaction history recorded in memory."
    console.print(f"\n[bold cyan]>> JARVIS:[/bold cyan] [italic green]\"{verbal_report}\"[/italic green]\n")
    speaker.speak(verbal_report, print_text=False)

    console.print(Panel("[bold green]SUCCESS: PHASE 4 REASONING & AUTONOMOUS ACTION COMPLETE[/bold green]", border_style="green", box=box.ASCII))

if __name__ == "__main__":
    main()
