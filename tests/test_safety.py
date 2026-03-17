from app.services.safety import SafetyGuard


def test_mask_pii_replaces_email_and_phone() -> None:
    guard = SafetyGuard()
    text = "Email parent@example.com and call 0123456789."
    masked = guard.mask_pii(text)
    assert "[REDACTED_EMAIL]" in masked
    assert "[REDACTED_PHONE]" in masked


def test_validate_output_blocks_unsafe_tokens() -> None:
    guard = SafetyGuard()
    try:
        guard.validate_output("Share credit card details")
        assert False, "Expected ValueError for blocked token"
    except ValueError as exc:
        assert "Unsafe content token" in str(exc)
