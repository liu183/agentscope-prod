from __future__ import annotations

import importlib
import logging
from pathlib import Path
from typing import Any

import yaml
from agentscope.tool import Toolkit
from agentscope_runtime.tools.base import Tool as RuntimeTool
from agentscope_runtime.adapters.agentscope.tool import agentscope_tool_adapter
from agentscope_runtime.sandbox import (
    BaseSandbox,
    BrowserSandbox,
    FilesystemSandbox,
)

from .sandbox_tools import make_sandbox_tool

logger = logging.getLogger(__name__)

_TOOL_CACHE = {
    "mtime": None,
    "config": None,
}


def _import_from_string(path: str):
    if ":" not in path:
        raise ValueError("Import path must be like 'module:object'")
    module_path, obj_name = path.split(":", 1)
    module = importlib.import_module(module_path)
    return getattr(module, obj_name)


def _load_config(path: Path) -> dict:
    if not path.exists():
        logger.warning("Tools config not found: %s", path)
        return {}

    mtime = path.stat().st_mtime
    if _TOOL_CACHE["mtime"] != mtime:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        _TOOL_CACHE["mtime"] = mtime
        _TOOL_CACHE["config"] = data

    return _TOOL_CACHE.get("config") or {}


def _sandbox_map(sandboxes: list) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for sb in sandboxes:
        if isinstance(sb, BaseSandbox):
            mapping["base"] = sb
        elif isinstance(sb, BrowserSandbox):
            mapping["browser"] = sb
        elif isinstance(sb, FilesystemSandbox):
            mapping["filesystem"] = sb
    return mapping


def load_toolkit(config_path: Path, sandboxes: list) -> Toolkit:
    config = _load_config(Path(config_path))

    toolkit = Toolkit()
    sbx_map = _sandbox_map(sandboxes)

    for item in config.get("runtime_tools", []) or []:
        if not item or not item.get("enabled", True):
            continue
        try:
            tool_cls = _import_from_string(item["import"])
            tool: RuntimeTool = tool_cls(**(item.get("kwargs") or {}))

            adapted = agentscope_tool_adapter(
                tool,
                name=item.get("name"),
                description=item.get("description"),
            )
            toolkit.tools[adapted.name] = adapted
        except Exception as exc:
            logger.warning("Failed to load runtime tool %s: %s", item, exc)

    for item in config.get("sandbox_tools", []) or []:
        if not item or not item.get("enabled", True):
            continue
        sbx_name = (item.get("sandbox") or "").lower()
        sbx = sbx_map.get(sbx_name)
        if sbx is None:
            logger.warning("Sandbox '%s' not available", sbx_name)
            continue
        try:
            tool_func = make_sandbox_tool(
                sbx,
                method_name=item["method"],
                tool_name=item.get("name"),
                description=item.get("description"),
            )
            toolkit.register_tool_function(tool_func)
        except Exception as exc:
            logger.warning("Failed to load sandbox tool %s: %s", item, exc)

    return toolkit
