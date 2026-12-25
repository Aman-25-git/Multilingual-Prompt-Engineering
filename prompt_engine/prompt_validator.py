def validate_prompt(prompt_text: str) -> tuple[bool, str]:
    if not prompt_text or len(prompt_text.strip()) < 5:
        return False, "Rendered prompt is empty or too short."
    if len(prompt_text) > 16000:
        return False, "Rendered prompt exceeds maximum token window."
    return True, "Valid prompt"
