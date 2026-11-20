import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Force UTF-8 encoding across Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import uvicorn
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from server import app
from core.personality import get_boot_briefing
from audio.speaker import speaker
from core.orchestrator import orchestrator
from audio.listener import listener
from audio.wakeword import check_wake_word

console = Console(force_terminal=True, legacy_windows=False)

def start_server():
    """Runs the FastAPI HUD server on all network interfaces."""
    try:
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="warning")
    except Exception as e:
        print(f"[Server Error]: {e}")

def main():
    try:
        console.clear()
    except Exception:
        pass

    console.print(
        Panel(
            "[bold cyan]>>> J.A.R.V.I.S. AUTONOMOUS INTELLIGENCE SYSTEM - ONLINE <<<[/bold cyan]\n"
            "[dim cyan]ASUS TUF F15 (RTX 2050) | Hybrid Architecture | Windows 11[/dim cyan]",
            border_style="cyan",
            box=box.ASCII,
            expand=False
        )
    )

    # 1. Start Web HUD Dashboard Server in Background Thread
    console.print("[dim cyan]Starting Holographic Web HUD Server on port 8000...[/dim cyan]")
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    time.sleep(1.5)

    # Display Connection Details
    info_table = Table(box=box.ASCII, border_style="cyan")
    info_table.add_column("Interface", style="bold white")
    info_table.add_column("Access URL", style="bold cyan")
    info_table.add_column("Device", style="dim white")

    info_table.add_row("Local Desktop HUD", "http://localhost:8000", "Windows PC")
    info_table.add_row("Remote Mobile HUD", "http://10.124.190.240:8000", "iPhone 13 (Local Wi-Fi)")

    console.print(info_table)
    console.print()

    # 2. Open HUD in Default Browser
    try:
        webbrowser.open("http://localhost:8000")
    except Exception:
        pass

    # 3. Verbal Boot Sequence Briefing
    try:
        briefing = get_boot_briefing()
        console.print(f"[bold cyan]>> JARVIS:[/bold cyan] [italic green]\"{briefing}\"[/italic green]\n")
        speaker.speak(briefing, print_text=False)
    except Exception as e:
        console.print(f"[dim yellow]Initial voice briefing bypassed: {e}[/dim yellow]")

    console.print("[bold green]SUCCESS: JARVIS IS NOW ARMED AND LISTENING FOR COMMANDS[/bold green]")
    console.print("[dim cyan]Speak 'Hey Jarvis' into your microphone, or interact via the Web HUD.[/dim cyan]\n")

    # 4. Continuous Voice Loop (Protected against interruptions)
    while True:
        try:
            heard = listener.listen(timeout=5.0, phrase_time_limit=7.0)
            if heard:
                console.print(f"\n[bold white]Captured Voice:[/bold white] [cyan]\"{heard}\"[/cyan]")
                is_wake, command = check_wake_word(heard)
                
                target_cmd = command if is_wake and command else (heard if is_wake else "")
                
                if is_wake and not command:
                    wake_ack = "At your service, Sir. What can I do for you?"
                    console.print(f"[bold cyan]>> JARVIS:[/bold cyan] [italic green]\"{wake_ack}\"[/italic green]")
                    speaker.speak(wake_ack, print_text=False)
                    continue

                if target_cmd:
                    reply = orchestrator.process_text_input(target_cmd)
                    console.print(f"[bold cyan]>> JARVIS:[/bold cyan] [italic green]\"{reply}\"[/italic green]")
                    speaker.speak(reply, print_text=False)

        except KeyboardInterrupt:
            console.print("\n[yellow]JARVIS shutting down gracefully. Have a pleasant day, Sir.[/yellow]")
            break
        except Exception as e:
            # Prevent loop termination on any transient audio error
            time.sleep(0.5)

if __name__ == "__main__":
    main()
