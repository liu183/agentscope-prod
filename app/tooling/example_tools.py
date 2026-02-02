from __future__ import annotations

from pydantic import BaseModel

from agentscope_runtime.tools.base import Tool


class EchoInput(BaseModel):
    text: str


class EchoOutput(BaseModel):
    text: str


class EchoTool(Tool[EchoInput, EchoOutput]):
    name = "echo"
    description = "Echo the input text."

    async def _arun(self, args: EchoInput) -> EchoOutput:
        return EchoOutput(text=args.text)
