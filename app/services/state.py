from __future__ import annotations

from agentscope_runtime.engine.services.agent_state import InMemoryStateService


def create_state_service() -> InMemoryStateService:
    return InMemoryStateService()
