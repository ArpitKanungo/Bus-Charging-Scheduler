import json
from pathlib import Path
from scheduler.models import ScenarioConfig


def load_scenario(file_path: str) -> ScenarioConfig:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Missing {file_path}")
    with open(path, 'r') as f:
        data = json.load(f)
    return ScenarioConfig(**data)