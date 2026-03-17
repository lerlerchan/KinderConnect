from dataclasses import dataclass


@dataclass(frozen=True)
class RuntimeResult:
    runtime: str
    text: str


class ModelAdapter:
    def __init__(self, runtime_priority: list[str]) -> None:
        self.runtime_priority = runtime_priority

    def generate(self, prompt: str, stage_name: str, max_response_chars: int) -> RuntimeResult:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        if max_response_chars <= 0:
            raise ValueError("max_response_chars must be greater than zero.")

        text = f"{stage_name.title()} stage output (stub)."
        if "foundry_local" in self.runtime_priority:
            return RuntimeResult(
                runtime="foundry_local",
                text=text[:max_response_chars],
            )
        if "ollama" in self.runtime_priority:
            return RuntimeResult(
                runtime="ollama",
                text=text[:max_response_chars],
            )
        raise RuntimeError("No supported local runtime is configured.")
