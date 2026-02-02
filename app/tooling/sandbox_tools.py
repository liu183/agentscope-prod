from __future__ import annotations

from typing import Callable

from agentscope_runtime.adapters.agentscope.tool import sandbox_tool_adapter


def make_sandbox_tool(
    sandbox,
    method_name: str,
    tool_name: str | None = None,
    description: str | None = None,
) -> Callable:
    if not hasattr(sandbox, method_name):
        raise AttributeError(
            f"Sandbox {sandbox} has no method '{method_name}'",
        )

    method = getattr(sandbox, method_name)

    def _tool(**kwargs):
        return method(**kwargs)

    _tool.__name__ = tool_name or method_name
    if description:
        _tool.__doc__ = description

    return sandbox_tool_adapter(_tool)
