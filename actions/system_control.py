import os
import subprocess
import webbrowser
from pathlib import Path
from typing import Optional, Dict, Any

import screen_brightness_control as sbc
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Standard application registry for quick launching
APP_MAPPINGS = {
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "notepad": "notepad.exe",
    "notes": "notepad.exe",
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "browser": "msedge.exe",
    "file explorer": "explorer.exe",
    "files": "explorer.exe",
    "explorer": "explorer.exe",
    "task manager": "taskmgr.exe",
    "vscode": "code.cmd",
    "code": "code.cmd",
    "vs code": "code.cmd",
    "settings": "start ms-settings:",
    "spotify": "spotify.exe",
    "terminal": "wt.exe",
    "powershell": "powershell.exe",
    "cmd": "cmd.exe"
}

def open_app(app_name: str) -> Dict[str, Any]:
    """Launches an application by name or keyword."""
    app_lower = app_name.lower().strip()
    target = APP_MAPPINGS.get(app_lower, app_lower)
    
    try:
        if target.startswith("start "):
            os.system(target)
        else:
            # Try running executable or Windows Start protocol
            subprocess.Popen(target, shell=True)
            
        return {"status": "success", "message": f"Opening {app_name}"}
    except Exception as e:
        return {"status": "error", "message": f"Unable to launch {app_name}: {str(e)}"}

def close_app(app_name: str) -> Dict[str, Any]:
    """Terminates an application process cleanly."""
    app_lower = app_name.lower().strip()
    exe_target = APP_MAPPINGS.get(app_lower, app_lower)
    if not exe_target.endswith(".exe"):
        exe_target += ".exe"

    try:
        cmd = f"taskkill /IM {exe_target} /F"
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if res.returncode == 0:
            return {"status": "success", "message": f"Closed {app_name}"}
        else:
            return {"status": "warning", "message": f"{app_name} does not appear to be running."}
    except Exception as e:
        return {"status": "error", "message": f"Error terminating {app_name}: {str(e)}"}

def open_url(query_or_url: str) -> Dict[str, Any]:
    """Opens a website or performs a web search in the default browser."""
    target = query_or_url.strip()
    if not (target.startswith("http://") or target.startswith("https://")):
        if "." in target and " " not in target:
            url = f"https://{target}"
        else:
            # Perform web search
            url = f"https://www.google.com/search?q={target.replace(' ', '+')}"
    else:
        url = target

    webbrowser.open(url)
    return {"status": "success", "message": f"Opening {url}"}

def _get_volume_interface():
    """Helper to get pycaw master volume interface."""
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))

def get_system_volume() -> int:
    """Gets current master volume percentage (0 - 100)."""
    try:
        volume = _get_volume_interface()
        current_scalar = volume.GetMasterVolumeLevelScalar()
        return round(current_scalar * 100)
    except Exception:
        return 50

def set_system_volume(percent: int) -> Dict[str, Any]:
    """Sets master volume percentage (0 - 100)."""
    try:
        percent = max(0, min(100, percent))
        volume = _get_volume_interface()
        volume.SetMasterVolumeLevelScalar(percent / 100.0, None)
        return {"status": "success", "volume": percent, "message": f"Master volume adjusted to {percent} percent."}
    except Exception as e:
        return {"status": "error", "message": f"Could not adjust volume: {str(e)}"}

def get_screen_brightness() -> Optional[int]:
    """Gets primary monitor brightness percentage."""
    try:
        b = sbc.get_brightness()
        if isinstance(b, list) and len(b) > 0:
            return b[0]
        return b
    except Exception:
        return None

def set_screen_brightness(percent: int) -> Dict[str, Any]:
    """Sets monitor brightness percentage (0 - 100)."""
    try:
        percent = max(0, min(100, percent))
        sbc.set_brightness(percent)
        return {"status": "success", "brightness": percent, "message": f"Brightness adjusted to {percent} percent."}
    except Exception as e:
        return {"status": "error", "message": f"Could not adjust brightness: {str(e)}"}

def capture_screen(save_path: Optional[Path] = None) -> Optional[Path]:
    """Takes a full screen screenshot and returns the file path, or None if desktop is locked/headless."""
    if save_path is None:
        cache_dir = Path(__file__).resolve().parent.parent / "cache" / "vision"
        cache_dir.mkdir(parents=True, exist_ok=True)
        save_path = cache_dir / "desktop_snapshot.png"

    try:
        screenshot = pyautogui.screenshot()
        screenshot.save(str(save_path))
        return save_path
    except Exception as e:
        # Fallback to mss or report locked desktop
        try:
            import mss
            with mss.MSS() as sct:
                monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                sct_img = sct.grab(monitor)
                mss.tools.to_png(sct_img.rgb, sct_img.size, output=str(save_path))
                return save_path
        except Exception:
            # Expected when machine is locked or running in a headless background session
            return None

def lock_workstation():
    """Locks the Windows computer."""
    subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
