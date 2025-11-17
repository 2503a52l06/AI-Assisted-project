import os
from typing import Optional, Literal
from datetime import datetime
import json

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
try:
    from openai import OpenAI
except ImportError:
    # Avoid crashing when the 'openai' package isn't installed so the rest
    # of the app (or helpful error messages) can still run.
    OpenAI = None
    print("Warning: 'openai' package not installed. Install dependencies with 'pip install -r requirements.txt' to enable AI features.")

from dotenv import load_dotenv
from typing import List
import sqlite3

from database import init_db, DATABASE_NAME

# Load environment variables (like OPENAI_API_KEY) from a .env file
load_dotenv() 

# --- INITIALIZATION ---
app = FastAPI(title="AI-Assisted To-Do List Backend")

# Add CORS middleware to allow browser requests from frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the OpenAI client (it automatically looks for the OPENAI_API_KEY env var)
if OpenAI is None:
    # The package wasn't importable; leave the client as None and let
    # request-time code surface a helpful HTTP error if AI functionality
    # is attempted.
    openai_client = None
else:
    try:
        openai_client = OpenAI()
    except Exception as e:
        print(f"Error initializing OpenAI client: {e}")
        # You might want to raise an error or handle this more gracefully in production
        openai_client = None


# Initialize DB at startup
@app.on_event("startup")
def startup_event():
    try:
        init_db()
        print("Database initialized.")
    except Exception as e:
        print(f"Warning: database initialization failed: {e}")

# --- PYDANTIC SCHEMA: The desired AI output structure ---
# This class defines the EXACT JSON format the AI must return.

class TaskMetadata(BaseModel):
    """Defines the structure for AI-extracted task metadata."""
    
    # Use Literal to restrict the acceptable values for Priority and Category
    priority: Literal['HIGH', 'MEDIUM', 'LOW'] = Field(
        ..., description="The urgency of the task. Must be one of HIGH, MEDIUM, or LOW."
    )
    category: Literal['Work', 'Personal', 'Finance', 'Home', 'Health', 'Errand', 'Other'] = Field(
        ..., description="The primary area this task belongs to. Choose the best fit from the defined list."
    )
    # deadline is Optional and must be in ISO 8601 format if present
    deadline: Optional[datetime] = Field(
        None, description="The specific date and time for the task's deadline, formatted as ISO 8601 (YYYY-MM-DDTHH:MM:SS), or null if no clear date is mentioned."
    )

# --- API REQUEST/RESPONSE MODELS ---

class TaskInput(BaseModel):
    """The data structure expected from the frontend."""
    description: str = Field(..., min_length=5, example="Email the Q3 report to John by 5 PM Friday.")

class TaskSuggestion(TaskMetadata):
    """The complete response sent back to the frontend."""
    description: str


class TaskCreate(BaseModel):
    description: str = Field(..., min_length=1)
    priority: Optional[Literal['HIGH', 'MEDIUM', 'LOW']] = None
    category: Optional[Literal['Work', 'Personal', 'Finance', 'Home', 'Health', 'Errand', 'Other']] = None
    deadline: Optional[datetime] = None


class TaskInDB(BaseModel):
    id: int
    description: str
    priority: Literal['HIGH', 'MEDIUM', 'LOW']
    category: Literal['Work', 'Personal', 'Finance', 'Home', 'Health', 'Errand', 'Other']
    deadline: Optional[datetime] = None
    is_completed: bool = False
    created_at: Optional[datetime] = None
    # Indicates whether the AI was used to enrich this task
    ai_used: bool = False

# --- CORE AI FUNCTION ---

def get_ai_suggestions(task_text: str) -> TaskMetadata:
    """Sends task text to OpenAI and returns structured metadata."""
    if not openai_client:
        raise HTTPException(status_code=500, detail="OpenAI client not initialized.")

    current_time = datetime.now().isoformat()
    
    # 1. Define the System Prompt: Instruct the model on its role and rules
    system_prompt = (
        "You are a professional task management AI. Your goal is to analyze the user's "
        "task description and extract the required metadata into a strict JSON object. "
        "Base all date and time calculations on the current date and time: "
        f"**{current_time}**. Resolve any relative dates (e.g., 'next Monday', 'in three days') "
        "into the absolute ISO 8601 deadline format."
    )

    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini", # Cost-effective and fast model
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": task_text}
            ],
            # 2. Enforce Structured Output: Use the Pydantic schema to guide the AI
            response_format={
                "type": "json_object", 
                "schema": TaskMetadata.model_json_schema()
            }
        )
        
        # 3. Parse and Validate: The output is guaranteed to be JSON (usually)
        json_output = response.choices[0].message.content
        
        # Pydantic validates the JSON structure against the TaskMetadata class
        return TaskMetadata.model_validate_json(json_output)

    except Exception as e:
        print(f"OpenAI API Error: {e}")
        # Fallback in case of API failure or severe JSON parsing issues
        # Provide a default low-impact suggestion
        return TaskMetadata(priority="MEDIUM", category="Other", deadline=None)

# --- API ENDPOINTS ---

@app.post("/api/suggest_task", response_model=TaskSuggestion)
async def suggest_task_metadata(task: TaskInput):
    """
    Endpoint for the frontend to send a raw task description and receive 
    AI-generated metadata suggestions.
    """
    
    # Get structured suggestions from the AI
    suggestions = get_ai_suggestions(task.description)
    
    # Combine original description with AI-suggestions for the response
    return TaskSuggestion(
        description=task.description,
        priority=suggestions.priority,
        category=suggestions.category,
        deadline=suggestions.deadline
    )


def _row_to_task(row: sqlite3.Row) -> TaskInDB:
    # Convert sqlite row to TaskInDB
    deadline = None
    if row[4] is not None:
        try:
            deadline = datetime.fromisoformat(row[4])
        except Exception:
            deadline = None

    created_at = None
    if row[6] is not None:
        try:
            created_at = datetime.fromisoformat(row[6])
        except Exception:
            created_at = None

    return TaskInDB(
        id=row[0],
        description=row[1],
        priority=row[2],
        category=row[3],
        deadline=deadline,
        is_completed=bool(row[5]),
        created_at=created_at,
    )


@app.post("/api/tasks", response_model=TaskInDB)
def create_task(task: TaskCreate):
    """Create a task. If priority/category are missing, use AI to suggest them."""
    # If AI is available and metadata missing, attempt to enrich
    priority = task.priority
    category = task.category
    deadline = task.deadline
    ai_used = False

    if (priority is None or category is None) and openai_client:
        try:
            suggestion = get_ai_suggestions(task.description)
            if priority is None:
                priority = suggestion.priority
            if category is None:
                category = suggestion.category
            if deadline is None:
                deadline = suggestion.deadline
            ai_used = True
        except HTTPException:
            # Leave fields as-is if AI fails
            pass

    # If AI is not available or failed to infer, use sane defaults instead
    if priority is None:
        priority = "MEDIUM"
    if category is None:
        category = "Other"

    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (description, priority, category, deadline_date, is_completed) VALUES (?, ?, ?, ?, ?)",
        (task.description, priority, category, deadline.isoformat() if deadline else None, 0),
    )
    conn.commit()
    task_id = cursor.lastrowid
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=500, detail="Failed to create task")

    task_obj = _row_to_task(row)
    # attach ai_used flag to the returned object
    task_obj.ai_used = ai_used
    return task_obj


@app.get("/api/tasks", response_model=List[TaskInDB])
def list_tasks(
    completed: Optional[bool] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None
):
    """List tasks with optional filtering by completion status, category, priority, and search term."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []
    
    if completed is not None:
        query += " AND is_completed = ?"
        params.append(1 if completed else 0)
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    if priority:
        query += " AND priority = ?"
        params.append(priority)
    
    if search:
        query += " AND description LIKE ?"
        params.append(f"%{search}%")
    
    query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return [_row_to_task(row) for row in rows]


@app.get("/api/tasks/{task_id}", response_model=TaskInDB)
def get_task(task_id: int):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Task not found")
    return _row_to_task(row)


@app.put("/api/tasks/{task_id}", response_model=TaskInDB)
def update_task(task_id: int, task: TaskCreate):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET description = ?, priority = ?, category = ?, deadline_date = ? WHERE id = ?",
        (task.description, task.priority, task.category, task.deadline.isoformat() if task.deadline else None, task_id),
    )
    conn.commit()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Task not found after update")
    return _row_to_task(row)


@app.patch("/api/tasks/{task_id}/toggle-completion", response_model=TaskInDB)
def toggle_task_completion(task_id: int):
    """Toggle the completion status of a task."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    # First get the current status
    cursor.execute("SELECT is_completed FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Toggle the status
    new_status = 0 if row[0] else 1
    
    # Update the task
    cursor.execute(
        "UPDATE tasks SET is_completed = ? WHERE id = ?",
        (new_status, task_id),
    )
    conn.commit()
    
    # Get the updated task
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Task not found after update")
    return _row_to_task(row)


@app.post("/api/tasks/{task_id}/duplicate", response_model=TaskInDB)
def duplicate_task(task_id: int):
    """Create a duplicate of an existing task."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    # Get the task to duplicate
    cursor.execute("SELECT description, priority, category, deadline_date FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Create a new task with the same data
    cursor.execute(
        "INSERT INTO tasks (description, priority, category, deadline_date, is_completed) VALUES (?, ?, ?, ?, ?)",
        (row[0], row[1], row[2], row[3], 0),  # New task is always uncompleted
    )
    conn.commit()
    
    # Get the new task
    new_task_id = cursor.lastrowid
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (new_task_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=500, detail="Failed to create duplicate task")
    return _row_to_task(row)


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": "deleted", "id": task_id}

# NOTE: A separate endpoint (e.g., @app.post("/api/tasks")) would be used to 
# save the final, user-validated task data into the SQLite database.

# --- RUNNING THE SERVER ---
# To run this code, open your terminal in the directory containing this file and run:
# uvicorn main:app --reload


if __name__ == "__main__":
    # Allow running the app with `python main.py` for convenience. This
    # will still require the dependencies to be installed.
    try:
        import uvicorn
        uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
    except Exception as e:
        print("Unable to start server with uvicorn. Make sure dependencies are installed:")
        print("  pip install -r requirements.txt")
        print(f"Error: {e}")