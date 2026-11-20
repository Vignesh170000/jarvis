import json
from pathlib import Path
from typing import Dict, Any, List

class JarvisMemory:
    def __init__(self, memory_file: Path):
        self.memory_file = memory_file
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        if self.memory_file.exists():
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "user_preferences": {
                "preferred_volume": 60,
                "preferred_brightness": 80,
                "voice_speed": "normal"
            },
            "conversation_history": [],
            "reminders": [],
            "custom_facts": {}
        }

    def save(self):
        try:
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Memory] Failed to save memory state: {e}")

    def add_conversation(self, role: str, content: str):
        """Appends a turn to conversation history (maintains rolling window of last 20 turns)."""
        history: List[Dict[str, str]] = self.data.setdefault("conversation_history", [])
        history.append({"role": role, "content": content})
        if len(history) > 20:
            self.data["conversation_history"] = history[-20:]
        self.save()

    def get_recent_history(self, count: int = 6) -> List[Dict[str, str]]:
        return self.data.get("conversation_history", [])[-count:]

    def remember_fact(self, key: str, value: Any):
        """Stores a personalized fact about the user."""
        self.data.setdefault("custom_facts", {})[key] = value
        self.save()

    def get_fact(self, key: str, default: Any = None) -> Any:
        return self.data.get("custom_facts", {}).get(key, default)

# Global memory instance
memory_path = Path(__file__).resolve().parent.parent / "cache" / "jarvis_memory.json"
memory = JarvisMemory(memory_path)
