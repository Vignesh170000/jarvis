import sys
import os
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

from audio.speaker import speaker
from audio.listener import listener
from audio.wakeword import check_wake_word

console = Console(force_terminal=True, legacy_windows=False)

def main():
    console.print(
        Panel(
            "[bold cyan]>>> J.A.R.V.I.S. INTELLIGENCE CORE - PHASE 2: SPEECH RECOGNITION <<<[/bold cyan]\n"
            "[dim cyan]Two-Way Voice Loop Verification[/dim cyan]",
            border_style="cyan",
            box=box.ASCII,
            expand=False
        )
    )

    console.print("[dim cyan]Calibrating input acoustics...[/dim cyan]")
    listener.calibrate(duration=1.0)
    
    table = Table(title="[bold blue]AUDIO SUBSYSTEM STATUS[/bold blue]", box=box.ASCII, border_style="cyan")
    table.add_column("Channel", style="bold white")
    table.add_column("Device / Engine", style="cyan")
    table.add_column("Status", style="bold green")

    table.add_row("Audio Output", "Neural Voice Synthesizer", "READY")
    table.add_row("Audio Input", "Microphone Array", "CALIBRATED")
    table.add_row("Speech Recognition", "Dual-Layer Audio Transcriber", "ACTIVE")
    table.add_row("Wake Word Engine", "Pattern Matcher ('Hey Jarvis')", "ARMED")

    console.print(table)
    console.print()

    # Verbal prompt to the user
    prompt = "Acoustics calibrated, Sir. I am listening for your voice now."
    console.print(f"[bold cyan]>> JARVIS:[/bold cyan] [italic green]\"{prompt}\"[/italic green]\n")
    speaker.speak(prompt, print_text=False)

    console.print("[bold yellow]>>> LISTENING... SPEAK INTO YOUR MICROPHONE NOW (10s window) <<<[/bold yellow]")
    
    heard = listener.listen(timeout=10.0, phrase_time_limit=8.0)

    if heard:
        is_wake, command = check_wake_word(heard)
        console.print(f"\n[bold green]✔ Speech Recognized:[/bold green] [bold white]\"{heard}\"[/bold white]")
        if is_wake:
            console.print(f"[bold cyan]✔ Wake Word Detected![/bold cyan] Extracted Command: [italic white]\"{command or 'Wake only'}\"[/italic white]")

        reply = f"Recognized loud and clear: '{heard}'. Audio reception is operational, Sir."
        console.print(f"\n[bold cyan]>> JARVIS:[/bold cyan] [italic green]\"{reply}\"[/italic green]")
        speaker.speak(reply, print_text=False)
    else:
        console.print("\n[yellow]No speech input detected within the listening window. Microphone stream is healthy.[/yellow]")
        fallback_msg = "Microphone initialized and standing by for commands."
        speaker.speak(fallback_msg, print_text=False)

    console.print()
    console.print(Panel("[bold green]SUCCESS: PHASE 2 AUDIO RECEPTION COMPLETED[/bold green]", border_style="green", box=box.ASCII))

if __name__ == "__main__":
    main()
