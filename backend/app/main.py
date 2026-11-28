from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, Path, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import func, or_, select, text
from sqlalchemy.exc import DBAPIError, TimeoutError as SATimeoutError
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import get_db
from app.models import Task
from app.schemas import DeleteResult, Status, StatusInput, TaskInput, TaskList, TaskOutput

app = FastAPI(title=get_settings().app_name)
Id = Annotated[int, Path(gt=0)]

class Health(BaseModel):
    status: str

class DatabaseHealth(Health):
    database: str

@app.exception_handler(DBAPIError)
def database_error(request: Request, exc: DBAPIError):
    code = 503 if exc.connection_invalidated or exc.__class__.__name__ in ('OperationalError', 'InterfaceError') else 500
    return JSONResponse(status_code=code, content={'detail': 'Database unavailable' if code == 503 else 'Internal server error'})

@app.exception_handler(SATimeoutError)
def database_timeout(request: Request, exc: SATimeoutError):
    return JSONResponse(status_code=503, content={'detail': 'Database unavailable'})

def find_task(db, id):
    task = db.get(Task, id)
    if task is None:
        raise HTTPException(status_code=404, detail='Task not found')
    return task

@app.get('/health', operation_id='GetHealth', summary='API health', description='Check the API process.', response_model=Health)
def health():
    return {'status': 'healthy'}

@app.get('/health/db', operation_id='GetDatabaseHealth', summary='Database health', description='Run SELECT 1 against SQL Server.', response_model=DatabaseHealth)
def db_health(db: Session = Depends(get_db)):
    db.execute(text('SELECT 1'))
    return {'status': 'healthy', 'database': 'connected'}

@app.get('/tasks', operation_id='GetTasks', summary='List tasks', description='Filter, search and paginate tasks in ID order.', response_model=TaskList)
def list_tasks(status: Status | None = None, search: str | None = None, offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    conditions = []
    if status is not None:
        conditions.append(Task.status == status)
    if search:
        conditions.append(or_(Task.title.contains(search, autoescape=True), Task.description.contains(search, autoescape=True)))
    total = db.scalar(select(func.count()).select_from(Task).where(*conditions))
    items = db.scalars(select(Task).where(*conditions).order_by(Task.id).offset(offset).limit(limit)).all()
    return {'items': items, 'total': total, 'offset': offset, 'limit': limit}

@app.get('/tasks/{id}', operation_id='GetTask', summary='Get task', description='Get a task by ID.', response_model=TaskOutput)
def read_task(id: Id, db: Session = Depends(get_db)):
    return find_task(db, id)

@app.post('/tasks', operation_id='CreateTask', summary='Create task', description='Create a task with database-generated ID and timestamps.', response_model=TaskOutput, status_code=201)
def create_task(data: TaskInput, db: Session = Depends(get_db)):
    task = Task(**data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@app.put('/tasks/{id}', operation_id='UpdateTask', summary='Replace task', description='Replace title, description and status.', response_model=TaskOutput)
def update_task(id: Id, data: TaskInput, db: Session = Depends(get_db)):
    task = find_task(db, id)
    for key, value in data.model_dump().items():
        setattr(task, key, value)
    task.updated_at = func.sysutcdatetime()
    db.commit()
    db.refresh(task)
    return task

@app.patch('/tasks/{id}/status', operation_id='UpdateTaskStatus', summary='Update status', description='Change the status and update timestamp.', response_model=TaskOutput)
def update_status(id: Id, data: StatusInput, db: Session = Depends(get_db)):
    task = find_task(db, id)
    task.status = data.status
    task.updated_at = func.sysutcdatetime()
    db.commit()
    db.refresh(task)
    return task

@app.delete('/tasks/{id}', operation_id='DeleteTask', summary='Delete task', description='Delete a task by ID.', response_model=DeleteResult)
def delete_task(id: Id, db: Session = Depends(get_db)):
    task = find_task(db, id)
    db.delete(task)
    db.commit()
    return {'success': True, 'id': id}
