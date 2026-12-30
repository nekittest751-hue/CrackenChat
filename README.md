# CrackenChat

CrackenChat is an AI chat and agent workspace. The product direction is **Auto-first**: the user describes the goal, and the assistant decides whether it needs tools such as web search, code execution, or file operations.

## Current status

This repository currently contains the first responsive frontend preview:

- Claude-inspired two-column chat layout with mobile navigation.
- Local conversation history stored in browser localStorage.
- One **Auto** interaction mode; no manual Chat / Agent / Research mode switch.
- Expandable-style activity trace shown with assistant messages.
- Settings for an OpenAI-compatible chat-completions endpoint (intended for CrackenZen integration).
- Responsive layout for phones, tablets, and desktop.

**Important:** this is a UI/API-connection preview, not the finished autonomous agent. Without an API endpoint, the interface explains that the model is not connected. The activity trace is currently a frontend preview and must not be treated as proof that real tools ran.

## Run locally

Open `index.html` in a browser. No build step is required.

## Render Static Site

- Build command: leave empty
- Publish directory: `.`

## API connection

Open Settings and enter an OpenAI-compatible endpoint, API key (if required), and model name. The browser sends a non-streaming request with a `messages` array.

For production, connect the frontend to CrackenZen through a server-side backend. Do not expose production API keys in browser storage. The current browser-side settings are for development preview only.

## Planned architecture

- **CrackenZen** — model and tool API gateway.
- **CrackenChat** — chat UI, task orchestration, tool selection, and user-facing activity timeline.
- **VibeCracken** — desktop coding agent and skill runtime.

## Next implementation milestones

1. Define CrackenZen API contract and authentication.
2. Add real tool registry and automatic tool selection.
3. Add server-side agent loop with step limits, cancellation, and permission checks.
4. Stream assistant output and live tool events to the UI.
5. Add file attachments, artifact preview, and export.
6. Add persistent user accounts and cloud-synced chat history.
