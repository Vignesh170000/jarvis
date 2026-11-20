# J.A.R.V.I.S. Personal AI Assistant

An autonomous desktop AI assistant engineered specifically for Windows 11 and optimized for your **ASUS TUF Gaming F15 (Intel Core i5-11260H, 16 GB RAM, NVIDIA GeForce RTX 2050 4GB VRAM)**.

---

## Features

- **Neural Voice Synthesis:** Articulate, high-clarity speech using Edge Neural TTS (`en-GB-RyanNeural`) + built-in ElevenLabs connector.
- **Speech Recognition:** Ambient-calibrated voice capture with wake-word detection (*"Hey Jarvis"*).
- **Hardware Telemetry:** Real-time monitoring of CPU load, RAM usage, RTX 2050 GPU temperature, VRAM allocation, and Battery power.
- **Windows Automation:**
  - Launch & close applications (Notepad, Calculator, Chrome, VS Code, Spotify, etc.)
  - Regulate master volume & screen brightness
  - Web navigation & Google searches
  - Desktop screen capture
  - Workstation lock
- **Futuristic Holographic Web HUD:**
  - Animated Arc Reactor AI core
  - Dynamic audio waveform canvas
  - Live hardware telemetry gauges
  - Interactive chat and quick-action triggers
- **Remote Access (iPhone 13):**
  - Responsive mobile HUD accessible from any device on your local network.

---

## Quick Start

### 1. Launch on Windows
Double-click `start_jarvis.bat` or run:
```powershell
python main.py
```
This automatically:
1. Starts the background HUD server.
2. Opens `http://localhost:8000` in your default browser.
3. Speaks the initial diagnostic boot briefing through your speakers.
4. Arms the continuous voice recognition loop (*"Hey Jarvis"*).

### 2. Access from your iPhone 13
1. Ensure your iPhone 13 is connected to the same Wi-Fi network as your laptop.
2. Open Safari and navigate to:
   ```
   http://10.124.190.240:8000
   ```
3. You can tap the glowing Arc Reactor core to trigger voice commands or control volume, brightness, and applications remotely from your phone.

---

## Configuration (`.env`)

To customize your assistant or enable cloud models, edit `.env`:
```env
# User Salutation
USER_NAME=Sir

# Optional ElevenLabs Voice (defaults to zero-cost high-fidelity Edge Neural TTS)
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=

# Cloud Intelligence (Google Gemini 2.0 Flash)
GEMINI_API_KEY=

# Local LLM (Ollama)
OLLAMA_HOST=http://127.0.0.1:11434
LOCAL_MODEL=llama3.2:3b
```
