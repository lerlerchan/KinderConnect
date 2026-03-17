import pytest

from app.services.model_adapter import ModelAdapter


def test_model_adapter_prefers_foundry_local() -> None:
    adapter = ModelAdapter(["foundry_local", "ollama"])
    result = adapter.generate("hello", stage_name="teacher", max_response_chars=50)
    assert result.runtime == "foundry_local"


def test_model_adapter_falls_back_to_ollama() -> None:
    adapter = ModelAdapter(["ollama"])
    result = adapter.generate("hello", stage_name="planner", max_response_chars=50)
    assert result.runtime == "ollama"


def test_model_adapter_raises_with_invalid_config() -> None:
    adapter = ModelAdapter([])
    with pytest.raises(RuntimeError):
        adapter.generate("hello", stage_name="parent", max_response_chars=50)
