import re
from typing import Tuple

# Standard activation patterns
WAKE_WORDS = ["hey jarvis", "hi jarvis", "ok jarvis", "okay jarvis", "hello jarvis", "jarvis"]

def check_wake_word(phrase: str) -> Tuple[bool, str]:
    """
    Checks if a transcribed phrase begins with or contains a wake word.
    Returns: (is_wake_word_present, extracted_command)
    """
    if not phrase:
        return False, ""

    cleaned = phrase.lower().strip()

    for word in WAKE_WORDS:
        # Check if the phrase starts with the wake word
        pattern = rf"^{re.escape(word)}\b[,\s]*(.*)"
        match = re.match(pattern, cleaned)
        if match:
            command = match.group(1).strip()
            return True, command

        # Check if wake word is standalone
        if cleaned == word:
            return True, ""

    return False, phrase
