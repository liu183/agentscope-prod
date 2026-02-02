from __future__ import annotations

from agentscope.agent import ReActAgent
from agentscope.model import OpenAIChatModel
from agentscope.formatter import OpenAIChatFormatter
from agentscope.memory import InMemoryMemory
from agentscope.tool import Toolkit

from .config import Settings


def build_agent(toolkit: Toolkit, settings: Settings) -> ReActAgent:
    model = OpenAIChatModel(
        model_name=settings.model_name,
        api_key=settings.glm_api_key,
        stream=True,
        client_kwargs={
            "base_url": settings.glm_base_url,
        },
    )
    formatter = OpenAIChatFormatter()

    agent = ReActAgent(
        name=settings.app_name,
        sys_prompt=settings.system_prompt,
        model=model,
        formatter=formatter,
        toolkit=toolkit,
        memory=InMemoryMemory(),
        max_iters=settings.max_iters,
    )
    agent.set_console_output_enabled(False)
    return agent
