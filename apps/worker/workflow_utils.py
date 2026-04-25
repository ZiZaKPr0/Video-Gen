from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_workflow(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    raw = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(raw, dict) and raw.get('nodes') == []:
        return {}
    return raw if isinstance(raw, dict) else {}


def render_workflow(workflow: dict[str, Any], variables: dict[str, str]) -> dict[str, Any]:
    def transform(value: Any) -> Any:
        if isinstance(value, str):
            out = value
            for key, replacement in variables.items():
                out = out.replace(f'{{{{{key}}}}}', replacement)
            return out
        if isinstance(value, list):
            return [transform(item) for item in value]
        if isinstance(value, dict):
            return {k: transform(v) for k, v in value.items()}
        return value

    return transform(workflow)
