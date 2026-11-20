import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import psutil
import pynvml

def get_system_telemetry():
    """
    Collects real-time hardware telemetry: CPU, RAM, GPU (RTX 2050), and Battery status.
    """
    telemetry = {
        "cpu_usage_pct": psutil.cpu_percent(interval=0.1),
        "ram_total_gb": round(psutil.virtual_memory().total / (1024 ** 3), 1),
        "ram_used_gb": round(psutil.virtual_memory().used / (1024 ** 3), 1),
        "ram_usage_pct": psutil.virtual_memory().percent,
        "battery_pct": None,
        "battery_plugged": None,
        "gpu_name": "NVIDIA RTX 2050",
        "gpu_temp_c": None,
        "gpu_vram_total_mb": 4096,
        "gpu_vram_used_mb": None,
        "gpu_util_pct": None
    }

    # Battery
    battery = psutil.sensors_battery()
    if battery:
        telemetry["battery_pct"] = round(battery.percent)
        telemetry["battery_plugged"] = battery.power_plugged

    # GPU Telemetry via NVML
    try:
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        if device_count > 0:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            telemetry["gpu_name"] = pynvml.nvmlDeviceGetName(handle)
            if isinstance(telemetry["gpu_name"], bytes):
                telemetry["gpu_name"] = telemetry["gpu_name"].decode("utf-8")
            
            # Utilization
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            telemetry["gpu_util_pct"] = util.gpu
            
            # Temperature
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            telemetry["gpu_temp_c"] = temp
            
            # Memory
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            telemetry["gpu_vram_total_mb"] = round(mem.total / (1024 ** 2))
            telemetry["gpu_vram_used_mb"] = round(mem.used / (1024 ** 2))
        pynvml.nvmlShutdown()
    except Exception:
        # Fallback if NVML is not available at the moment
        pass

    return telemetry

def format_telemetry_summary():
    """Returns a short, conversational summary suitable for JARVIS speech."""
    t = get_system_telemetry()
    gpu_part = f"{t['gpu_name']} at {t['gpu_temp_c']}°C" if t['gpu_temp_c'] else t['gpu_name']
    battery_part = f"Battery is at {t['battery_pct']} percent." if t['battery_pct'] is not None else "Power is connected."
    return (
        f"All systems are online and nominal. "
        f"CPU load is at {t['cpu_usage_pct']} percent. "
        f"Memory utilization is at {t['ram_usage_pct']} percent. "
        f"Graphics processing unit is {gpu_part}. "
        f"{battery_part}"
    )
