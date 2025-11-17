# AI-Assisted To-Do List Backend

Quick setup and run instructions (PowerShell on Windows):

1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

3. Provide an OpenAI API key (optional; required for AI features)

Create a `.env` file in the project root with:

```
OPENAI_API_KEY=your_api_key_here
```

4. Run the server

- Developer (auto-reload):

```powershell
python main.py
```

- Or (explicit uvicorn):

```powershell
uvicorn main:app --reload
```

Notes
- If you run `python main.py` and the `openai` package is not installed, the app will still start but AI endpoints will return a 500 if they try to use OpenAI. Install dependencies using the commands above to enable full functionality.
- The project expects Pydantic v2 APIs (e.g., `model_validate_json`).

Frontend

A minimal React (Vite) frontend is included in the `frontend/` folder.

To run the frontend (in a separate terminal):

```powershell
cd frontend
npm install
npm run dev
```

The frontend expects the backend to be accessible at `http://127.0.0.1:8000` and calls `/api/tasks` to create and list tasks.
