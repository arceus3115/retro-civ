# retro-civ

Hybrid ECS civilization prototype with a Python game engine and a separate web UI.

## Architecture

The project is now split into two layers:

- **Engine / backend (`src/retro_civ`)**
  - Pure game logic, ECS state, systems, factories, and rules
  - Adapter layer in `src/retro_civ/service.py` for serializing state and applying commands
  - HTTP + WebSocket API in `src/retro_civ/api.py`
- **Frontend (`frontend/`)**
  - React app for UI and controls
  - Phaser.js rendering on HTML Canvas
  - Communicates with backend via REST and WebSockets

## Backend setup

### 1) Create and activate virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install backend dependencies

```bash
pip install -r requirements.txt
pip install -e .
```

### 3) Run backend API

```bash
retro-civ-api
```

or

```bash
python -m uvicorn retro_civ.api:app --host 127.0.0.1 --port 8000
```

## Frontend setup

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite runs on `http://127.0.0.1:5173` and proxies `/api` to backend port `8000`.

## API endpoints

- `GET /api/v1/health`
- `POST /api/v1/sessions` - creates a new game session
- `GET /api/v1/sessions/{session_id}` - retrieves current session state
- `POST /api/v1/sessions/{session_id}/turn` - applies player commands and advances one turn
- `WS /api/v1/sessions/{session_id}/ws` - streams live state updates

### Example turn payload

```json
{
  "commands": [
    {
      "type": "move",
      "entity_id": 27,
      "dx": 1,
      "dy": 0
    }
  ]
}
```

## CLI mode

The original CLI loop remains available:

```bash
python play.py
```

## Tests

Run all tests:

```bash
pytest
```

Run service tests only:

```bash
pytest tests/test_service.py
```
