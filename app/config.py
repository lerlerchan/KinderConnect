import os
from dataclasses import dataclass


def _parse_runtime_priority(raw: str) -> list[str]:
    items = [item.strip() for item in raw.split(",") if item.strip()]
    if not items:
        return ["foundry_local", "ollama"]
    return items


@dataclass(frozen=True)
class Settings:
    db_path: str
    model_runtime_priority: list[str]


def get_settings() -> Settings:
    return Settings(
        db_path=os.getenv("KC_DB_PATH", "data\\kinderconnect.db"),
        model_runtime_priority=_parse_runtime_priority(
            os.getenv("KC_MODEL_PRIORITY", "foundry_local,ollama")
        ),
    )
