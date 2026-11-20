from .system_control import (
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
from .file_manager import search_files, get_recent_downloads

__all__ = [
    "open_app",
    "close_app",
    "open_url",
    "get_system_volume",
    "set_system_volume",
    "get_screen_brightness",
    "set_screen_brightness",
    "capture_screen",
    "lock_workstation",
    "search_files",
    "get_recent_downloads"
]
