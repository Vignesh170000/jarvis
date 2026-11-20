import speech_recognition as sr
from typing import Optional, Callable

class JarvisListener:
    def __init__(self, energy_threshold: int = 300, dynamic_energy: bool = True):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.dynamic_energy_threshold = dynamic_energy
        self.recognizer.pause_threshold = 0.8  # Seconds of non-speaking before a phrase is considered complete
        self.microphone = sr.Microphone()
        self._calibrated = False

    def calibrate(self, duration: float = 1.0):
        """Calibrates microphone against ambient room noise."""
        print("[Listener] Calibrating microphone for ambient room acoustics...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=duration)
        self._calibrated = True
        print(f"[Listener] Calibration complete. Energy threshold set to: {self.recognizer.energy_threshold:.1f}")

    def listen(self, 
               timeout: Optional[float] = 5.0, 
               phrase_time_limit: Optional[float] = 10.0,
               on_status_change: Optional[Callable[[str], None]] = None) -> Optional[str]:
        """
        Listens to microphone input and converts speech to text.
        Status states: 'listening', 'transcribing', 'idle'
        """
        if not self._calibrated:
            self.calibrate(duration=0.8)

        if on_status_change:
            on_status_change("listening")

        try:
            with self.microphone as source:
                # Capture audio stream
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout, 
                    phrase_time_limit=phrase_time_limit
                )

            if on_status_change:
                on_status_change("transcribing")

            # High-accuracy online recognition (fast, zero VRAM overhead)
            text = self.recognizer.recognize_google(audio)
            text = text.strip()

            if on_status_change:
                on_status_change("idle")

            return text

        except sr.WaitTimeoutError:
            if on_status_change:
                on_status_change("idle")
            return None
        except sr.UnknownValueError:
            # User spoke, but audio could not be deciphered
            if on_status_change:
                on_status_change("idle")
            return None
        except sr.RequestError as e:
            print(f"[Listener] Network service error: {e}")
            if on_status_change:
                on_status_change("idle")
            return None
        except Exception as e:
            print(f"[Listener] Audio capture error: {e}")
            if on_status_change:
                on_status_change("idle")
            return None

# Global listener instance
listener = JarvisListener()
