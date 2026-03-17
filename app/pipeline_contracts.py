from dataclasses import dataclass


@dataclass(frozen=True)
class StageContract:
    name: str
    max_prompt_chars: int
    max_response_chars: int


PIPELINE_CONTRACTS = [
    StageContract(name="teacher", max_prompt_chars=2400, max_response_chars=1200),
    StageContract(name="planner", max_prompt_chars=1800, max_response_chars=900),
    StageContract(name="parent", max_prompt_chars=1800, max_response_chars=900),
]
