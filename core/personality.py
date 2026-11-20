from datetime import datetime
from config import USER_NAME
from core.telemetry import get_system_telemetry

ASSISTANT_SYSTEM_PROMPT = f"""
You are an advanced, articulate, and highly capable personal desktop AI assistant serving {USER_NAME}.
Tone and Demeanor:
- Refined, polite, clear, and proactive.
- Address the user respectfully as '{USER_NAME}'.
- Deliver concise, highly informative verbal responses suitable for speech synthesis.
- Provide direct answers and confirm completed system actions smoothly.
"""

def get_greeting() -> str:
    """Generates a time-appropriate greeting for the user."""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return f"Good morning, {USER_NAME}."
    elif 12 <= hour < 18:
        return f"Good afternoon, {USER_NAME}."
    else:
        return f"Good evening, {USER_NAME}."

def get_boot_briefing() -> str:
    """Generates the initial startup hardware diagnostic briefing."""
    greeting = get_greeting()
    t = get_system_telemetry()
    
    gpu_desc = f"{t['gpu_name']}"
    if t['gpu_temp_c'] is not None:
        gpu_desc += f" operating at {t['gpu_temp_c']} degrees Celsius"
        
    vram_used = t['gpu_vram_used_mb']
    vram_total = t['gpu_vram_total_mb']
    vram_info = f"{vram_used} of {vram_total} megabytes assigned" if vram_used is not None else "ready"
    
    battery_info = ""
    if t['battery_pct'] is not None:
        plugged_str = "connected to power" if t['battery_plugged'] else "running on battery"
        battery_info = f"Battery status is {t['battery_pct']} percent, {plugged_str}."

    briefing = (
        f"{greeting} System initialized and standing by. "
        f"Memory utilization is at {t['ram_usage_pct']} percent. "
        f"{gpu_desc}, with video memory {vram_info}. "
        f"{battery_info} "
        f"All systems are operational."
    )
    return briefing
