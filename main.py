
from fastapi import FastAPI, Depends,HTTPException
from contextlib import asynccontextmanager
from config import create_db_and_tables, get_session
from models import Todo, TodoCreate, TodoUpdate
from sqlmodel import Session, select, delete

@asynccontextmanager
async def lifespan(app:FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)


@app.get("/")
def health():
    return {
        "message" : "Server is running"
    }


@app.get("/todos")
def get_all_todos(session: Session =  Depends(get_session)):
    query = select(Todo)

    todos = session.exec(query)
    if not todos:
        raise HTTPException(status_code=404, detail="todos not found")

    return {
            "message" : "Getting all todos",
            "todos": [todo for todo in todos]
        }
   

@app.get("/todos/{id}")
def get_single_todo(id: int, session:Session=  Depends(get_session)):
    todo = session.get(Todo, id)

    if not todo:
            raise HTTPException(status_code=404, detail="todo not found")
    
    return {
        "message": "Todo got sucessfully",
        "todo": todo
    }


@app.post("/todos")
def create_todo(todo: TodoCreate, session:Session =  Depends(get_session)):
    
    query = select(Todo).where(Todo.task == todo.task, Todo.description == todo.description)

    existing = session.exec(query).first()
    if existing:
        raise HTTPException(status_code=400, detail="Todo with same name and description already exists")

    todo = Todo(task = todo.task, description=todo.description, completed=todo.completed)
    session.add(todo)
    session.commit()
    session.refresh(todo)

    return {
        "message" : "todo created successfully",
        "todo": todo
    }

@app.patch("/todos/{id}")
def update_todo(id: int, todo: TodoUpdate, session:Session =  Depends(get_session)):
    
    query = select(Todo).where(Todo.id == id)

    existing = session.exec(query).first()
    if not existing:
        raise HTTPException(status_code=400, detail="todo does not exsist")

    existing.completed = todo.completed
    session.commit()

    return {
        "message" : "todo updated successfully",
        "todo": todo
    }


@app.delete("/todos/{id}")
def delete_todo_id(id: int, session:Session =  Depends(get_session)):
    todo = session.get(Todo, id)

    if not todo:
        raise HTTPException(status_code=400, detail="todo does not exsist")

    session.delete(todo)
    session.commit()

    return {
        "message": "Delete successful"
    }
    

@app.delete("/todos")
def delete_all_todo(session:Session =  Depends(get_session)):
    session.exec(delete(Todo))
    session.commit()

    return {
        "message": "Todo table is now empty"
    }



if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
