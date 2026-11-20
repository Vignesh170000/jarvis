import os
import time
import asyncio
import hashlib
import pygame
import edge_tts
import requests
from pathlib import Path
from config import AUDIO_CACHE_DIR, JARVIS_NEURAL_VOICE, ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID

class JarvisSpeaker:
    def __init__(self):
        # Initialize pygame audio mixer silently
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"[Warning] Pygame mixer init failed: {e}")

    async def _generate_edge_tts(self, text: str, output_file: Path) -> bool:
        """Generates voice audio using Edge Neural TTS (Free, high-fidelity)."""
        try:
            # We tune rate and pitch slightly to match the calm, articulate JARVIS delivery
            communicate = edge_tts.Communicate(
                text=text,
                voice=JARVIS_NEURAL_VOICE,
                rate="-2%",
                pitch="-3Hz"
            )
            await communicate.save(str(output_file))
            return True
        except Exception as e:
            print(f"[Error] Edge-TTS error: {e}")
            return False

    def _generate_elevenlabs(self, text: str, output_file: Path) -> bool:
        """Generates voice audio using ElevenLabs API if key is configured."""
        if not ELEVENLABS_API_KEY:
            return False
        
        voice_id = ELEVENLABS_VOICE_ID or "pNInz6obpgDQGcFmaJgB" # Default Adam / British custom
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": ELEVENLABS_API_KEY,
            "Content-Type": "application/json"
        }
        data = {
            "text": text,
            "model_id": "eleven_turbo_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.8
            }
        }
        try:
            response = requests.post(url, json=data, headers=headers, timeout=10)
            if response.status_code == 200:
                with open(output_file, "wb") as f:
                    f.write(response.content)
                return True
            else:
                print(f"[Warning] ElevenLabs returned {response.status_code}, falling back to Edge-TTS")
                return False
        except Exception as e:
            print(f"[Warning] ElevenLabs request failed: {e}")
            return False

    def speak(self, text: str, print_text: bool = True):
        """
        Main speech invocation. Automatically checks ElevenLabs first (if configured),
        falling back seamlessly to high-definition Edge Neural TTS.
        """
        if not text or not text.strip():
            return

        if print_text:
            print(f"\n[JARVIS]: {text}\n")

        # Create unique cached audio file based on text hash
        text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()[:10]
        audio_file = AUDIO_CACHE_DIR / f"jarvis_{text_hash}.mp3"

        # If audio doesn't exist in cache, generate it
        if not audio_file.exists():
            success = False
            if ELEVENLABS_API_KEY:
                success = self._generate_elevenlabs(text, audio_file)
            
            if not success:
                # Use Edge-TTS
                asyncio.run(self._generate_edge_tts(text, audio_file))

        # Play audio
        if audio_file.exists():
            try:
                pygame.mixer.music.load(str(audio_file))
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    time.sleep(0.05)
            except Exception as e:
                print(f"[Error] Audio playback error: {e}")

# Global instance for easy import
speaker = JarvisSpeaker()
