"""
Starter FastAPI project: a Todo API with full CRUD.

Concepts covered:
- Path & query parameters
- Pydantic models for request/response validation
- SQLModel (SQLAlchemy + Pydantic) for a real SQLite database
- Dependency injection (get_session)
- Proper HTTP status codes & error handling
- Automatic interactive docs (/docs)
"""

from typing import Optional
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlmodel import SQLModel, Field, Session, create_engine, select


# ---------- Database setup ----------

DATABASE_URL = "sqlite:///./todos.db"
engine = create_engine(DATABASE_URL, echo=False)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs on startup
    create_db_and_tables()
    yield
    # Runs on shutdown (nothing needed here for SQLite)


# ---------- Models ----------

class TodoBase(SQLModel):
    title: str = Field(index=True, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    completed: bool = Field(default=False)


class Todo(TodoBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class TodoCreate(TodoBase):
    pass


class TodoUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoRead(TodoBase):
    id: int


# ---------- App ----------

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(
    title="Todo API",
    description="A starter FastAPI project to practice CRUD, validation, and DB access.",
    version="1.0.0",
    lifespan=lifespan,
)


app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

@app.get("/", tags=["root"])
def read_root():
    html_path = BASE_DIR / "templates" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


# ---------- CRUD Endpoints ----------

@app.post("/todos", response_model=TodoRead, status_code=201, tags=["todos"])
def create_todo(todo: TodoCreate, session: Session = Depends(get_session)):
    """Create a new todo item."""
    db_todo = Todo.model_validate(todo)
    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return db_todo


@app.get("/todos", response_model=list[TodoRead], tags=["todos"])
def list_todos(
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    session: Session = Depends(get_session),
):
    """List todos, optionally filtered by completion status, with pagination."""
    query = select(Todo)
    if completed is not None:
        query = query.where(Todo.completed == completed)
    query = query.offset(skip).limit(limit)
    return session.exec(query).all()


@app.get("/todos/{todo_id}", response_model=TodoRead, tags=["todos"])
def get_todo(todo_id: int, session: Session = Depends(get_session)):
    """Get a single todo by ID."""
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")
    return todo


@app.patch("/todos/{todo_id}", response_model=TodoRead, tags=["todos"])
def update_todo(todo_id: int, todo_update: TodoUpdate, session: Session = Depends(get_session)):
    """Partially update a todo (only send fields you want to change)."""
    db_todo = session.get(Todo, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")

    update_data = todo_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_todo, key, value)

    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return db_todo


@app.delete("/todos/{todo_id}", status_code=204, tags=["todos"])
def delete_todo(todo_id: int, session: Session = Depends(get_session)):
    """Delete a todo by ID."""
    todo = session.get(Todo, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")
    session.delete(todo)
    session.commit()
    return None
