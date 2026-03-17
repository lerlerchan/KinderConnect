import re


class SafetyGuard:
    _email_re = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
    _phone_re = re.compile(r"\b\d{8,15}\b")
    _blocked_tokens = ("password", "credit card")

    def mask_pii(self, text: str) -> str:
        masked = self._email_re.sub("[REDACTED_EMAIL]", text)
        masked = self._phone_re.sub("[REDACTED_PHONE]", masked)
        return masked

    def validate_output(self, text: str) -> None:
        lower = text.lower()
        for token in self._blocked_tokens:
            if token in lower:
                raise ValueError(f"Unsafe content token detected: {token}")
