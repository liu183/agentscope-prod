from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List
import os


def _get_env(name: str, default: str | None = None, required: bool = False) -> str:
    value = os.getenv(name, default)
    if required and (value is None or str(value).strip() == ""):
        raise RuntimeError(f"Missing required env var: {name}")
    return value if value is not None else ""


def _split_csv(value: str | None) -> List[str]:
    if value is None:
        return []
    return [v.strip() for v in str(value).split(",") if v.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_description: str
    host: str
    port: int
    model_name: str
    glm_api_key: str
    glm_base_url: str
    api_keys: List[str]
    sandbox_types: List[str]
    tools_config: Path
    system_prompt: str
    max_iters: int

    @staticmethod
    def load() -> "Settings":
        project_root = Path(__file__).resolve().parents[1]
        tools_default = project_root / "app" / "tooling" / "tools.yaml"

        return Settings(
            app_name=_get_env("APP_NAME", "AgentScope Prod"),
            app_description=_get_env(
                "APP_DESCRIPTION",
                "Production AgentScope Runtime App",
            ),
            host=_get_env("HOST", "127.0.0.1"),
            port=int(_get_env("PORT", "8090")),
            model_name=_get_env("MODEL_NAME", "glm-4.5-air"),
            glm_api_key=_get_env("GLM_API_KEY", required=True),
            glm_base_url=_get_env(
                "GLM_BASE_URL",
                "https://open.bigmodel.cn/api/paas/v4/",
            ),
            api_keys=_split_csv(_get_env("APP_API_KEYS", "")),
            sandbox_types=_split_csv(
                _get_env("SANDBOX_TYPES", "base,browser,filesystem"),
            ),
            tools_config=Path(_get_env("TOOLS_CONFIG", str(tools_default))),
            system_prompt=_get_env(
                "SYSTEM_PROMPT",
                "You are a helpful assistant. Use tools when needed.",
            ),
            max_iters=int(_get_env("MAX_ITERS", "10")),
        )


settings = Settings.load()
