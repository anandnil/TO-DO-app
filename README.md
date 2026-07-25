# FastAPI Starter: Todo API

A minimal but real Todo API — CRUD endpoints, request/response validation,
and a SQLite database. Built to practice hands-on FastAPI, not just read about it.

## What's inside

- `main.py` — the whole app: models, database setup, and all endpoints
- `requirements.txt` — the three packages you need

## Step 1: Set up your environment

```bash
# Create a virtual environment (keeps this project's packages isolated)
python -m venv venv

# Activate it
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Run the server

```bash
uvicorn main:app --reload
```

`--reload` restarts the server automatically whenever you edit `main.py` —
keep it on while you're developing.

You should see:
```
Uvicorn running on http://127.0.0.1:8000
```

## New UI dashboard

The app now includes a simple browser-based task dashboard at
**http://127.0.0.1:8000/**. It lets you:

- create new todos
- view your current task list
- mark items as complete or undo them
- delete tasks from the interface

This gives you a more polished experience while still using the same FastAPI
backend and SQLite storage.

## Step 3: Explore the interactive docs

Open **http://127.0.0.1:8000/docs** in your browser.

This is FastAPI's best feature for learning: it auto-generates a live UI
where you can call every endpoint, see the expected request/response shapes,
and try things out without writing any client code. Click "Try it out" on
any endpoint and just run it.

There's also **http://127.0.0.1:8000/redoc** for a cleaner read-only view
of the same API spec.

## Step 4: Try the endpoints

| Method | Path            | What it does                          |
|--------|-----------------|----------------------------------------|
| POST   | `/todos`        | Create a todo                          |
| GET    | `/todos`        | List todos (supports `?completed=true`, `?skip=`, `?limit=`) |
| GET    | `/todos/{id}`   | Get one todo                           |
| PATCH  | `/todos/{id}`   | Update one or more fields              |
| DELETE | `/todos/{id}`   | Delete a todo                          |

Example with curl:

```bash
# Create
curl -X POST http://127.0.0.1:8000/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn FastAPI", "description": "Finish the starter project"}'

# List
curl http://127.0.0.1:8000/todos

# Update (only send the fields you're changing)
curl -X PATCH http://127.0.0.1:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'

# Delete
curl -X DELETE http://127.0.0.1:8000/todos/1
```

Your data persists in a `todos.db` SQLite file in the project folder —
delete that file any time to start fresh.

## Step 5: Break it on purpose

The fastest way to understand validation is to see it fail. Try:

```bash
# Missing required field
curl -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" -d '{}'

# Title too long (over 100 chars)
curl -X POST http://127.0.0.1:8000/todos -H "Content-Type: application/json" \
  -d '{"title": "'"$(python3 -c 'print("a"*150)')"'"}'

# Nonexistent todo
curl http://127.0.0.1:8000/todos/9999
```

Notice how Pydantic gives you detailed 422 error messages for free — you
didn't write any of that validation logic yourself.

## Where to go next, in order

1. **Add a field to `Todo`** — e.g. `priority: int` or `due_date` — and watch
   how it flows through `TodoCreate`, `TodoUpdate`, and `TodoRead` automatically.
2. **Add a new resource** — e.g. `Category`, with a foreign key to `Todo`.
   This is where you'll learn relationships in SQLModel.
3. **Add authentication** — FastAPI's own docs have an excellent walkthrough:
   https://fastapi.tiangolo.com/tutorial/security/
4. **Write tests** — use `TestClient` from `fastapi.testclient`. Important
   gotcha: wrap it in `with TestClient(app) as client:` so startup/shutdown
   events (like creating DB tables) actually run.
5. **Add background tasks** — e.g. send a "reminder" print/log when a todo
   is created: https://fastapi.tiangolo.com/tutorial/background-tasks/
6. **Deploy it** — try Railway, Render, or Fly.io, all have free tiers that
   work well with a small FastAPI + SQLite app.

## Reference

- FastAPI docs (the best resource, genuinely): https://fastapi.tiangolo.com
- SQLModel docs: https://sqlmodel.tiangolo.com
- Pydantic docs: https://docs.pydantic.dev
