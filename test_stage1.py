import sys
import os
from pathlib import Path

# Add project root to Python module search path
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32" and sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Suppress pygame banner
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from core.telemetry import get_system_telemetry
from core.personality import get_boot_briefing
from audio.speaker import speaker

console = Console(force_terminal=True, legacy_windows=False)

def display_hud(telemetry: dict):
    """Renders a futuristic cybernetic HUD in the terminal."""
    try:
        console.clear()
    except Exception:
        pass
    
    # Title Banner (ASCII-safe for all Windows consoles)
    console.print(
        Panel(
            "[bold cyan]>>> J.A.R.V.I.S. INTELLIGENCE CORE - PHASE 1 INITIALIZATION <<<[/bold cyan]\n"
            "[dim cyan]Hybrid Local/Cloud Autonomous Assistant System[/dim cyan]",
            border_style="cyan",
            box=box.ASCII,
            expand=False
        )
    )

    # Telemetry Table
    table = Table(title="[bold blue]LIVE HARDWARE TELEMETRY[/bold blue]", box=box.ASCII, border_style="cyan")
    table.add_column("Subsystem", style="bold white")
    table.add_column("Metric", style="cyan")
    table.add_column("Status", style="bold green")

    table.add_row("Central Processor", f"{telemetry['cpu_usage_pct']}% Load", "NOMINAL")
    table.add_row("System Memory", f"{telemetry['ram_used_gb']} / {telemetry['ram_total_gb']} GB ({telemetry['ram_usage_pct']}%)", "OPTIMAL")
    
    gpu_temp = f"{telemetry['gpu_temp_c']} deg C" if telemetry['gpu_temp_c'] else "N/A"
    table.add_row(f"{telemetry['gpu_name']}", f"VRAM: {telemetry['gpu_vram_total_mb']} MB | Temp: {gpu_temp}", "ONLINE")

    if telemetry["battery_pct"] is not None:
        pwr_status = "Plugged In" if telemetry["battery_plugged"] else "Discharging"
        table.add_row("Power Unit", f"{telemetry['battery_pct']}% ({pwr_status})", "ONLINE")

    console.print(table)
    console.print()

def main():
    console.print("[dim cyan]Scanning hardware telemetry...[/dim cyan]")
    telemetry = get_system_telemetry()
    display_hud(telemetry)

    # Generate initial verbal status report
    briefing = get_boot_briefing()
    
    console.print("[bold cyan]>> Engaging Neural Audio Synthesizer...[/bold cyan]")
    console.print(f"[bold white]Spoken Briefing:[/bold white] [italic green]\"{briefing}\"[/italic green]\n")
    
    # Speak the diagnostic message
    speaker.speak(briefing, print_text=False)
    
    console.print(Panel("[bold green]SUCCESS: PHASE 1 VERIFICATION COMPLETE - AUDIO ENGINE READY[/bold green]", border_style="green", box=box.ASCII))

if __name__ == "__main__":
    main()
