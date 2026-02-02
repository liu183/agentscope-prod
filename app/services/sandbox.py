from __future__ import annotations

import os
from typing import List

from agentscope_runtime.engine.services.sandbox import SandboxService


class NullSandboxService:
    def __init__(self) -> None:
        self._health = True

    async def start(self) -> None:
        return None

    async def stop(self) -> None:
        return None

    async def health(self) -> bool:
        return self._health

    def connect(self, session_id: str, user_id: str | None = None, sandbox_types=None) -> List:
        return []

    def release(self, session_id: str, user_id: str | None = None) -> bool:
        return True


def _sandbox_enabled() -> bool:
    value = os.getenv("ENABLE_SANDBOX", "true").strip().lower()
    return value in {"1", "true", "yes"}


def create_sandbox_service():
    if not _sandbox_enabled():
        return NullSandboxService()
    return SandboxService(base_url=None, bearer_token=None, drain_on_stop=True)
