# AgentScope Production App (GLM4.5-air)

This project is a production-ready AgentScope Runtime app with:
- /process SSE
- OpenAI Response API compatible endpoint
- AG-UI endpoint
- Dynamic tool loading (tools.yaml)
- Embedded sandbox (Base + Browser + Filesystem)
- API key authentication (Authorization: Bearer)

## Quick start

1) Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2) Install dependencies:

```bash
pip install -r requirements.txt
```

3) Configure environment variables:

```bash
setx GLM_API_KEY "YOUR_GLM_KEY"
setx APP_API_KEYS "YOUR_SERVICE_KEY"
```

Optional (defaults provided):

```bash
setx GLM_BASE_URL "https://open.bigmodel.cn/api/paas/v4/"
setx MODEL_NAME "glm-4.5-air"
```

4) Run the service:

```bash
python -m app.main
```

The service listens on `http://127.0.0.1:8090` by default.

## Endpoints

- SSE Agent API: `POST /process`
- Response API compatible: `POST /compatible-mode/v1/responses`
- AG-UI: `POST /ag-ui`
- Health: `GET /health`

## Authentication

Use the service key in the Authorization header:

```
Authorization: Bearer <APP_API_KEYS>
```

## Example: /process (SSE)

```bash
curl -N   -X POST "http://127.0.0.1:8090/process"   -H "Authorization: Bearer YOUR_SERVICE_KEY"   -H "Content-Type: application/json"   -d "{"input":[{"role":"user","content":[{"type":"text","text":"Hello"}]}]}"
```

## Example: Response API compatible

```bash
curl -N   -X POST "http://127.0.0.1:8090/compatible-mode/v1/responses"   -H "Authorization: Bearer YOUR_SERVICE_KEY"   -H "Content-Type: application/json"   -d "{"model":"glm-4.5-air","input":"Hello","stream":true}"
```

## Tools

Dynamic tool loading is configured in `app/tooling/tools.yaml`.

- `runtime_tools`: Python classes derived from `agentscope_runtime.tools.base.Tool`
- `sandbox_tools`: Methods on sandbox instances (base/browser/filesystem)

Modify `tools.yaml` and the loader will pick up changes automatically.

## Sandbox

Embedded sandboxes require Docker. If Docker is not available, disable sandbox usage:

```bash
setx ENABLE_SANDBOX "0"
```

When disabled, sandbox tools in tools.yaml will be skipped.
