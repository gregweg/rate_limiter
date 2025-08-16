# Rate Limiter (Python)

A lightweight, production-ready rate-limiting library with:
- In-memory and (optional) Redis storage
- Token Bucket and Sliding Window algorithms
- Async-first with sync wrappers
- Decorator and FastAPI middleware

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt
```

### Example: FastAPI

```bash
uvicorn examples.fastapi_app:app --reload
```

Then request `http://localhost:8000/hello` repeatedly to see limiting in action.

## Install

```bash
pip install -r requirements.txt
```

## Tests

```bash
pytest -q
```

## Design

- **Storage**: thin interface so algorithms don't care where counters live
- **Algorithms**: interchangeable (token bucket / sliding window)
- **Extensibility**: implement a new `Storage` or `Algorithm` without touching others
