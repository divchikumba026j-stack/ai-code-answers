## Exercise :Getting Started with FastAPI

## Part 1: Understanding FastAPI

-Fast API purpose ,design philosopy ,and key futures 

Design Philosopy 

-Fast to run

   Built on Starlette (ASGI) and Pydantic. Performance on par with Node.js and Go.

-Fast to code

   Type hints drive editor autocompletion, reducing bugs and development time significantly.

-Standards-based

Built on OpenAPI and JSON Schema — auto-generates interactive Swagger & ReDoc docs.

-Production-ready

Used at scale by Microsoft, Uber, Netflix. Security utilities built-in (OAuth2, JWT).

-ML-friendly

Favourite for serving ML models — async support handles concurrent inference requests.

-Modular

APIRouter enables clean code organisation across large projects and microservices.

## Key Feture 


-High performance — on par with Node.js & Go

Built on Starlette (ASGI) and Uvicorn. Benchmarks consistently place FastAPI among the fastest Python frameworks. Async-first architecture means thousands of concurrent connections without thread overhead.
vs Flask/Django: 10–30× faster throughput in async workloads

-Automatic data validation with zero extra code

Pydantic validates all request data (path params, query params, bodies, headers) from type annotations alone. Invalid data returns a structured 422 response automatically — no manual validation logic needed.
vs Flask: no Marshmallow/Cerberus setup; vs Django: no DRF serializer boilerplate

-Auto-generated interactive API documentation

OpenAPI schema is derived directly from your code — type annotations, docstrings, response models. Swagger UI and ReDoc are served automatically. Documentation is always in sync with implementation.
vs Flask/Django: no flask-restx, no drf-spectacular setup; docs never go stale

## Part 2 : Creating a API

-Generate a basic 'Hello World' example for FastAPI with comments explaining each part."

from fastapi import FastAPI

# 1 — Create the FastAPI application instance.
#     This is the core object — it acts as
#     both the app and the main router.
app = FastAPI()


# 2 — Define a path operation.
#     @app.get("/") registers the function below
#     as the handler for GET requests to "/".
@app.get("/")
async def root():
    # 3 — Return a dict. FastAPI automatically
    #     serialises it to a JSON response.
    return {"message": "Hello World"}


# 4 — A second endpoint showing path parameters.
#     FastAPI infers the type from the annotation
#     and validates + converts it automatically.
@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello, {name}!"}

## Part 3 : Enhancing the API

from fastapi import FastAPI
from pydantic import BaseModel

# 1 — Define the request body schema by
#     subclassing Pydantic's BaseModel.
#     Each field is a Python type annotation.
class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True  # optional with default

app = FastAPI()

# 2 — Declare the model as a parameter.
#     FastAPI sees it's a BaseModel subclass
#     and expects a JSON request body.
@app.post("/items/")
async def create_item(item: Item):
    # 3 — item is already validated + typed.
    #     Access fields as normal attributes.
    return {
        "name": item.name,
        "price": item.price,
        "in_stock": item.in_stock,
    }


## Three tabs to work through:

Tab 1 — "basic model"

 shows the minimal pattern: subclass BaseModel, annotate fields with Python types, then declare the model as a function parameter. FastAPI does the rest — parsing, validation, and a 422 response if anything is wrong.

Tab 2 — "field constraints" 
introduces Field(), which lets you add rules like gt=0 (price must be positive), min_length/max_length on strings, and Optional[T] for fields that don't have to be sent. All constraints show up automatically in /docs. Hover the annotations to highlight the relevant lines.

Tab 3 — "live validator" is a working simulation of the POST /items/ endpoint. Fill in the form and hit "Validate & send" — it mirrors exactly what FastAPI + Pydantic would do: a 200 OK with the parsed payload if everything is valid, or a 422 with the structured error detail if something fails. Try leaving name blank or setting price to -10 to see the error format.

## Part 4 : Exercise Challenge

 A simple example 

 from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import date

app = FastAPI()

# Data model
class Todo(BaseModel):
    id: int
    title: str
    description: str
    due_date: date
    completed: bool = False

class TodoCreate(BaseModel):
    title: str
    description: str
    due_date: date

# In-memory "database"
todos: List[Todo] = []
current_id = 1

# 1. Create a new to-do
@app.post("/todos", response_model=Todo)
def create_todo(todo: TodoCreate):
    global current_id
    new_todo = Todo(
        id=current_id,
        title=todo.title,
        description=todo.description,
        due_date=todo.due_date,
        completed=False
    )
    todos.append(new_todo)
    current_id += 1
    return new_todo

# 2. List all to-dos (with optional filter)
@app.get("/todos", response_model=List[Todo])
def get_todos(completed: Optional[bool] = None):
    if completed is None:
        return todos
    return [todo for todo in todos if todo.completed == completed]

# 3. Mark a to-do as completed
@app.put("/todos/{todo_id}/complete", response_model=Todo)
def complete_todo(todo_id: int):
    for todo in todos:
        if todo.id == todo_id:
            todo.completed = True
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")

# 4. Delete a to-do
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos.pop(index)
            return {"message": "Todo deleted"}
    raise HTTPException(status_code=404, detail="Todo not found")



## Implemantations 

Pydantic Models for to do items

from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from enum import Enum

class Status(str, Enum):
    pending = "pending"
    completed = "completed"

class TodoBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=5)
    due_date: date

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=5)
    due_date: Optional[date]
    status: Optional[Status]

class TodoResponse(TodoBase):
    id: int
    status: Status

    class Config:
        orm_mode = True

## FastAPI and CRUD Endpoints

from fastapi import FastAPI, HTTPException, Query
from typing import List

app = FastAPI(
    title="To-Do API",
    description="A simple To-Do API with filtering and validation",
    version="1.0.0"
)

# In-memory storage
todos = []
current_id = 1


# CREATE
@app.post("/todos", response_model=TodoResponse, status_code=201)
def create_todo(todo: TodoCreate):
    global current_id
    new_todo = {
        "id": current_id,
        "status": Status.pending,
        **todo.dict()
    }
    todos.append(new_todo)
    current_id += 1
    return new_todo


# READ (with filtering)
@app.get("/todos", response_model=List[TodoResponse])
def get_todos(
    status: Optional[Status] = Query(None),
    due_before: Optional[date] = Query(None),
    due_after: Optional[date] = Query(None)
):
    results = todos

    if status:
        results = [t for t in results if t["status"] == status]

    if due_before:
        results = [t for t in results if t["due_date"] <= due_before]

    if due_after:
        results = [t for t in results if t["due_date"] >= due_after]

    return results


# READ ONE
@app.get("/todos/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):
    for todo in todos:
        if todo["id"] == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


# UPDATE
@app.put("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, updates: TodoUpdate):
    for todo in todos:
        if todo["id"] == todo_id:
            update_data = updates.dict(exclude_unset=True)

            # Apply updates safely
            for key, value in update_data.items():
                todo[key] = value

            return todo

    raise HTTPException(status_code=404, detail="Todo not found")


# DELETE
@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    for i, todo in enumerate(todos):
        if todo["id"] == todo_id:
            todos.pop(i)
            return
    raise HTTPException(status_code=404, detail="Todo not found")


   //BASH
    uvicorn main:app --reload
 
   //OPEN 
    http://127.0.0.1:8000/docs
    http://127.0.0.1:8000/redoc