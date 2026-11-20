import os
import requests
from typing import List, Dict, Optional
from config import GEMINI_API_KEY, OLLAMA_HOST, LOCAL_MODEL
from core.personality import ASSISTANT_SYSTEM_PROMPT

class LLMClient:
    def __init__(self):
        self.gemini_key = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")
        self.ollama_host = OLLAMA_HOST
        self.local_model = LOCAL_MODEL

    def _query_gemini(self, prompt: str, history: List[Dict[str, str]]) -> Optional[str]:
        """Queries Google Gemini Flash API for low-latency reasoning."""
        key = self.gemini_key or os.getenv("GEMINI_API_KEY", "")
        if not key:
            return None

        # Build clean conversation history
        contents = []
        for turn in history[-4:]:
            role = "user" if turn["role"] == "user" else "model"
            contents.append({"role": role, "parts": [{"text": turn["content"]}]})
        
        # Add current user query
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {
            "systemInstruction": {
                "parts": [{"text": ASSISTANT_SYSTEM_PROMPT.strip()}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 250
            }
        }

        # Try latest model with fallback if busy
        for model in ["gemini-3.8-flash", "gemini-2.5-flash"]:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            try:
                resp = requests.post(url, json=payload, timeout=12)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts and "text" in parts[0]:
                            return parts[0]["text"].strip()
                elif resp.status_code == 404:
                    continue  # Try next model candidate
            except Exception as e:
                print(f"[LLM] Gemini ({model}) request error: {e}")
            
        return None

    def _query_ollama(self, prompt: str, history: List[Dict[str, str]]) -> Optional[str]:
        """Queries local Ollama instance if active."""
        url = f"{self.ollama_host}/api/chat"
        messages = [{"role": "system", "content": ASSISTANT_SYSTEM_PROMPT}]
        for turn in history[-4:]:
            messages.append({"role": turn["role"], "content": turn["content"]})
        messages.append({"role": "user", "content": prompt})

        try:
            resp = requests.post(
                url, 
                json={"model": self.local_model, "messages": messages, "stream": False}, 
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("message", {}).get("content", "").strip()
        except Exception:
            pass

        return None

    def generate_response(self, user_query: str, history: List[Dict[str, str]]) -> str:
        """
        Unified response generation: tries Gemini -> then Ollama -> fallback.
        """
        # 1. Try Gemini Cloud
        if self.gemini_key:
            res = self._query_gemini(user_query, history)
            if res:
                return res

        # 2. Try Ollama Local
        res = self._query_ollama(user_query, history)
        if res:
            return res

        # 3. Intelligent Local Fallback Response
        q_lower = user_query.lower()
        if "who are you" in q_lower or "what are you" in q_lower:
            return "I am J.A.R.V.I.S., your personal AI assistant. I run directly on your Windows PC to manage your system, execute tasks, and assist you throughout the day."
        elif "how are you" in q_lower:
            return "All internal subroutines are performing at peak efficiency, Sir. Ready for your command."
        elif "thank" in q_lower:
            return "Always at your service, Sir."
        else:
            return f"I have processed your query, Sir: '{user_query}'. For unbounded general knowledge questions, you can connect your free Gemini API key in the configuration."

llm = LLMClient()
