# retro-civ

Hybrid ECS civilization skeleton for a simple 8-bit style strategy prototype.

## What is included

- Minimal ECS core with entity/component stores
- Systems for movement, combat cleanup, economy, and production
- Factories for basic entities (`warrior`, `city`)
- Turn loop runner
- Test suite with baseline behavior coverage
- Pre-commit hooks for lint and basic hygiene checks

## Quick start

### 1) Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
pip install -e .
```

### 3) Install git hooks

```bash
pre-commit install
```

This installs a pre-commit hook that runs checks before every commit.

## Run the game demo

```bash
python play.py
```

or

```bash
python -m retro_civ
```

or after editable install:

```bash
retro-civ
```

## Run tests

Run all tests:

```bash
pytest
```

Run one file:

```bash
pytest tests/test_game.py
```

Run one test by line number:

```bash
pytest tests/test_game.py:12
```
