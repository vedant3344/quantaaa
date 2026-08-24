from datetime import datetime
from typing import Literal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="FocusForge API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class Task(BaseModel):
    id: int
    title: str
    project: str
    time: str
    done: bool = False
    color: str = "violet"
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=140)
    project: str = "Quick capture"
class Habit(BaseModel):
    name: str
    streak: int
    done: bool = False
class FocusSession(BaseModel):
    running: bool
    started_at: str | None = None

state = {
    "tasks": [Task(id=1,title="Finalize Q3 product brief",project="Product strategy",time="09:00",done=True,color="mint"), Task(id=2,title="Deep work: landing page",project="Focus block",time="10:30",color="violet"), Task(id=3,title="Review research synthesis",project="Discovery",time="13:00",color="blue"), Task(id=4,title="Weekly team retro",project="Team ritual",time="16:30",color="orange")],
    "habits": [Habit(name="Morning pages",streak=12,done=True), Habit(name="Read 20 minutes",streak=8,done=True), Habit(name="Move your body",streak=5)],
    "focus": FocusSession(running=False),
}

@app.get("/health")
def health():
    return {"status": "ok", "service": "focusforge", "timestamp": datetime.utcnow().isoformat()}

@app.get("/dashboard")
def dashboard():
    tasks = state["tasks"]
    return {"tasks": tasks, "habits": state["habits"], "focus": state["focus"], "metrics": {"completed": sum(t.done for t in tasks), "total": len(tasks), "deep_work_minutes": 162, "focus_score": 87}}

@app.post("/tasks", response_model=Task)
def create_task(payload: TaskCreate):
    task = Task(id=max((t.id for t in state["tasks"]), default=0) + 1, title=payload.title, project=payload.project, time="Anytime")
    state["tasks"].append(task)
    return task

@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, done: bool):
    for task in state["tasks"]:
        if task.id == task_id:
            task.done = done
            return task
    return {"error": "Task not found"}

@app.post("/focus", response_model=FocusSession)
def set_focus(session: FocusSession):
    state["focus"] = session
    return session

@app.patch("/habits/{name}", response_model=Habit)
def toggle_habit(name: str, done: bool):
    for habit in state["habits"]:
        if habit.name == name:
            habit.done = done
            return habit
    return {"error": "Habit not found"}
