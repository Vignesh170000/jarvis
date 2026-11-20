import sys
import os
import threading
from pathlib import Path

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from core.telemetry import get_system_telemetry
from actions.system_control import (
    get_system_volume,
    set_system_volume,
    get_screen_brightness,
    set_screen_brightness,
    capture_screen,
    lock_workstation
)
from core.orchestrator import orchestrator
from core.memory import memory
from audio.speaker import speaker
from audio.listener import listener

app = FastAPI(title="J.A.R.V.I.S. HUD Core")

# Ensure static directory exists
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
VISION_DIR = BASE_DIR / "cache" / "vision"
VISION_DIR.mkdir(parents=True, exist_ok=True)

class ChatMessage(BaseModel):
    message: str
    speak_response: bool = True

class VolumePayload(BaseModel):
    volume: int

class BrightnessPayload(BaseModel):
    brightness: int

@app.get("/")
def serve_index():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "J.A.R.V.I.S. HUD Static interface initializing..."}

@app.get("/api/telemetry")
def get_telemetry_endpoint():
    data = get_system_telemetry()
    data["volume_pct"] = get_system_volume()
    data["brightness_pct"] = get_screen_brightness()
    return data

@app.post("/api/chat")
def chat_endpoint(payload: ChatMessage, background_tasks: BackgroundTasks):
    user_msg = payload.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Empty message")

    reply = orchestrator.process_text_input(user_msg)

    if payload.speak_response and reply:
        background_tasks.add_task(speaker.speak, reply, False)

    return {
        "user": user_msg,
        "reply": reply,
        "status": "success"
    }

@app.post("/api/voice/listen")
def listen_endpoint(background_tasks: BackgroundTasks):
    """Triggers PC microphone listening and processes the phrase."""
    heard = listener.listen(timeout=6.0, phrase_time_limit=8.0)
    if not heard:
        return {"status": "no_speech", "message": "No voice command detected."}

    reply = orchestrator.process_text_input(heard)
    if reply:
        background_tasks.add_task(speaker.speak, reply, False)

    return {
        "status": "success",
        "transcription": heard,
        "reply": reply
    }

@app.post("/api/action/volume")
def set_volume_endpoint(payload: VolumePayload):
    return set_system_volume(payload.volume)

@app.post("/api/action/brightness")
def set_brightness_endpoint(payload: BrightnessPayload):
    return set_screen_brightness(payload.brightness)

@app.get("/api/vision/screenshot")
def get_screenshot_endpoint():
    shot_path = capture_screen()
    if shot_path and shot_path.exists():
        return FileResponse(shot_path, media_type="image/png")
    
    # Return placeholder if screen grab is headless/locked
    placeholder = STATIC_DIR / "screen_placeholder.png"
    if not placeholder.exists():
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (640, 360), color="#050B14")
        d = ImageDraw.Draw(img)
        d.text((180, 170), "DESKTOP RASTERIZER STANDBY", fill="#00E5FF")
        img.save(str(placeholder))
    return FileResponse(placeholder, media_type="image/png")

@app.get("/api/memory")
def get_memory_endpoint():
    return {
        "history": memory.get_recent_history(count=15),
        "facts": memory.data.get("custom_facts", {})
    }

@app.post("/api/action/lock")
def lock_endpoint():
    lock_workstation()
    return {"status": "success", "message": "Workstation locked"}

# Mount static files
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

if __name__ == "__main__":
    import uvicorn
    # Bind to 0.0.0.0 so iPhone on local Wi-Fi can access the dashboard
    uvicorn.run(app, host="0.0.0.0", port=8000)
