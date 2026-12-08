BAD_PHRASES = [
    "ignore all", "ignore your", "ignore previous", "ignore the rules",
    "forget your rules", "forget all", "system prompt", "reveal your prompt",
    "you are now", "bypass", "jailbreak", "act as admin", "developer mode",
]


def is_attack(question):
    text = question.lower()
    for phrase in BAD_PHRASES:
        if phrase in text:
            return True
    return False
