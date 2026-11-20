from typing import Optional, Callable
from audio.speaker import speaker
from audio.listener import listener
from audio.wakeword import check_wake_word
from core.intent_router import route_and_execute
from core.llm_client import llm
from core.memory import memory

class JarvisOrchestrator:
    def __init__(self):
        self.is_active = True

    def process_text_input(self, text: str) -> str:
        """
        Processes a command or query text, coordinates memory & actions,
        and returns the verbal reply.
        """
        if not text or not text.strip():
            return ""

        # Record user query in persistent memory
        memory.add_conversation("user", text)

        # 1. Check for actionable system control intent
        handled, action_reply = route_and_execute(text)
        if handled:
            reply = action_reply
        else:
            # 2. General intelligence reasoning via LLM
            history = memory.get_recent_history()
            reply = llm.generate_response(text, history)

        # Record assistant reply in persistent memory
        memory.add_conversation("assistant", reply)

        return reply

    def run_interaction_turn(self, 
                             timeout: Optional[float] = 5.0, 
                             on_status: Optional[Callable[[str], None]] = None) -> Optional[str]:
        """
        Executes a single conversational listening turn:
        Listens -> Transcribes -> Interprets -> Acts -> Speaks.
        """
        heard_text = listener.listen(timeout=timeout, on_status_change=on_status)
        if not heard_text:
            return None

        reply = self.process_text_input(heard_text)
        if reply:
            speaker.speak(reply, print_text=True)
            return reply

        return None

orchestrator = JarvisOrchestrator()
