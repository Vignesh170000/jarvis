import re
from typing import Tuple, Dict, Any, Optional

from actions.system_control import (
    open_app,
    close_app,
    open_url,
    get_system_volume,
    set_system_volume,
    get_screen_brightness,
    set_screen_brightness,
    capture_screen,
    lock_workstation
)
from actions.file_manager import search_files
from core.telemetry import format_telemetry_summary
from core.personality import get_boot_briefing

def route_and_execute(command: str) -> Tuple[bool, str]:
    """
    Parses natural language commands. If an action is recognized, executes it
    and returns (True, verbal_reply). If it's a general question/conversation,
    returns (False, "").
    """
    cmd = command.lower().strip()
    if not cmd:
        return True, "I didn't quite catch that, Sir."

    # 1. System Telemetry / Diagnostics
    if any(k in cmd for k in ["system status", "telemetry", "diagnostics", "system report", "how is the system", "how is my pc", "hardware status", "battery status", "cpu status", "gpu status"]):
        return True, format_telemetry_summary()

    # 2. Volume Controls
    if "volume" in cmd or "sound" in cmd or "mute" in cmd:
        if "mute" in cmd:
            set_system_volume(0)
            return True, "Audio muted, Sir."
        
        # Check for numeric percentage
        numbers = re.findall(r"\b\d+\b", cmd)
        if numbers:
            val = int(numbers[0])
            set_system_volume(val)
            return True, f"Master volume adjusted to {val} percent."
        elif "up" in cmd or "increase" in cmd or "raise" in cmd:
            cur = get_system_volume()
            new_v = min(100, cur + 10)
            set_system_volume(new_v)
            return True, f"Volume raised to {new_v} percent."
        elif "down" in cmd or "decrease" in cmd or "lower" in cmd:
            cur = get_system_volume()
            new_v = max(0, cur - 10)
            set_system_volume(new_v)
            return True, f"Volume decreased to {new_v} percent."
        elif "what is" in cmd or "current" in cmd:
            cur = get_system_volume()
            return True, f"Current volume is at {cur} percent."

    # 3. Screen Brightness Controls
    if "brightness" in cmd or "screen light" in cmd:
        numbers = re.findall(r"\b\d+\b", cmd)
        if numbers:
            val = int(numbers[0])
            set_screen_brightness(val)
            return True, f"Display brightness set to {val} percent."
        elif "up" in cmd or "increase" in cmd:
            cur = get_screen_brightness() or 50
            new_b = min(100, cur + 10)
            set_screen_brightness(new_b)
            return True, f"Brightness increased to {new_b} percent."
        elif "down" in cmd or "decrease" in cmd:
            cur = get_screen_brightness() or 50
            new_b = max(10, cur - 10)
            set_screen_brightness(new_b)
            return True, f"Brightness decreased to {new_b} percent."

    # 4. Open Application
    open_match = re.search(r"\b(?:open|launch|start)\s+([a-zA-Z0-9_\s]+)", cmd)
    if open_match and not any(k in cmd for k in ["website", "google", "search", "youtube"]):
        target = open_match.group(1).strip()
        res = open_app(target)
        return True, f"Launching {target}, Sir."

    # 5. Close Application
    close_match = re.search(r"\b(?:close|quit|exit|terminate|kill)\s+([a-zA-Z0-9_\s]+)", cmd)
    if close_match:
        target = close_match.group(1).strip()
        res = close_app(target)
        return True, res["message"]

    # 6. Web Navigation & Search
    if "search for" in cmd or "google" in cmd:
        query = re.sub(r"^(?:search for|google|search)\s+", "", cmd).strip()
        open_url(query)
        return True, f"Searching the web for '{query}', Sir."
    
    if "open youtube" in cmd:
        open_url("https://www.youtube.com")
        return True, "Opening YouTube, Sir."

    # 7. Screenshot
    if "screenshot" in cmd or "screen capture" in cmd or "capture screen" in cmd:
        path = capture_screen()
        if path:
            return True, "Desktop screenshot captured and logged, Sir."
        else:
            return True, "Display capture is standing by for interactive mode."

    # 8. Lock PC
    if "lock my pc" in cmd or "lock screen" in cmd or "lock computer" in cmd:
        lock_workstation()
        return True, "Locking workstation now, Sir."

    # 9. Search Files
    find_match = re.search(r"\b(?:find file|search file|look for file)\s+([a-zA-Z0-9_\s\.]+)", cmd)
    if find_match:
        target_file = find_match.group(1).strip()
        results = search_files(target_file, max_results=3)
        if results:
            names = ", ".join([r["name"] for r in results])
            return True, f"Found {len(results)} matching files: {names}."
        else:
            return True, f"No files matching '{target_file}' were located in standard directories."

    # Not a direct system action -> route to conversational intelligence
    return False, ""
