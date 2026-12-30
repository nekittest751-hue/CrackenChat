# CrackenZen 0.1

CrackenZen is the shared API gateway for CrackenChat and VibeCracken.

## Current scope

- FastAPI service.
- Health endpoint: `GET /health`.
- Model list: `GET /v1/models`.
- OpenAI-compatible chat endpoint: `POST /v1/chat/completions`.
- Gateway API-key authentication.
- Provider credentials stay on the server.

This is a gateway, not a model. It does not contain or train an AI model. A compatible model provider must be configured before chat generation can work.

## Run locally

From the `cracken-zen` directory:

```bash
python -m pip install -r requirements.txt
```

Set environment variables from `.env.example`, then run:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

API docs: `/docs`.

## Render

- Root Directory: `cracken-zen`
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Set `CRACKENZEN_API_KEY`, `PROVIDER_BASE_URL`, `PROVIDER_API_KEY`, and `DEFAULT_MODEL` as Render environment variables. Do not commit real secrets.

## API usage

Send requests to `POST /v1/chat/completions` with:

```json
{
  "model": "provider-model-id",
  "messages": [
    {"role": "user", "content": "Hello"}
  ]
}
```

Include `Authorization: Bearer <CRACKENZEN_API_KEY>`.

## Current limitation

No model provider is configured by default. Until provider credentials and a model ID are supplied, generation intentionally returns a clear configuration error.
