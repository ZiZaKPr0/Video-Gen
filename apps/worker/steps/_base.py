from typing import Any


async def _pass_step(step: str, _ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    state['last_step'] = step
    history = state.setdefault('step_history', [])
    history.append(step)
    return state
