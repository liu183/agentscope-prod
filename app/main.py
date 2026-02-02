from __future__ import annotations

import logging
from typing import List

import uvicorn
from agentscope.pipeline import stream_printing_messages
from agentscope_runtime.engine import AgentApp
from agentscope_runtime.engine.schemas.agent_schemas import AgentRequest

from .auth import ApiKeyMiddleware
from .config import settings
from .agent_factory import build_agent
from .tooling.loader import load_toolkit
from .services.state import create_state_service
from .services.sandbox import create_sandbox_service

logger = logging.getLogger(__name__)

agent_app = AgentApp(
    app_name=settings.app_name,
    app_description=settings.app_description,
    endpoint_path="/process",
    response_type="sse",
    stream=True,
)


@agent_app.init
async def init_app(self):
    self.state_service = create_state_service()
    await self.state_service.start()

    self.sandbox_service = create_sandbox_service()
    await self.sandbox_service.start()


@agent_app.shutdown
async def shutdown_app(self):
    await self.state_service.stop()
    await self.sandbox_service.stop()


@agent_app.query(framework="agentscope")
async def query_app(
    self,
    msgs,
    request: AgentRequest = None,
    **kwargs,
):
    session_id = request.session_id
    user_id = request.user_id

    state = await self.state_service.export_state(
        user_id=user_id,
        session_id=session_id,
    )

    sandboxes = self.sandbox_service.connect(
        session_id=session_id,
        user_id=user_id,
        sandbox_types=settings.sandbox_types,
    )

    toolkit = load_toolkit(settings.tools_config, sandboxes)
    agent = build_agent(toolkit, settings)

    if state:
        agent.load_state_dict(state)

    async for msg, last in stream_printing_messages(
        agents=[agent],
        coroutine_task=agent(msgs),
    ):
        yield msg, last

    await self.state_service.save_state(
        user_id=user_id,
        session_id=session_id,
        state=agent.state_dict(),
    )


def create_app():
    app = agent_app.get_fastapi_app()
    app.add_middleware(
        ApiKeyMiddleware,
        api_keys=settings.api_keys,
        allow_paths={
            "/",
            "/health",
            "/healthz",
            "/docs",
            "/openapi.json",
            "/redoc",
        },
    )
    return app


if __name__ == "__main__":
    uvicorn.run(
        "app.main:create_app",
        host=settings.host,
        port=settings.port,
        factory=True,
        log_level="info",
    )
