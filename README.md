# Voice-to-Task Management MVP

A simple Voice-to-Task Management application built with **React.js, Python, FastAPI, OpenAI API, Pydantic, and Redis**.

Users speak a task instruction in the browser using the Web Speech API, review or edit the transcript, and submit it to the FastAPI backend. The backend uses OpenAI Structured Outputs to extract task fields, validates them with Pydantic, and stores valid tasks in Redis.

## 1. Prerequisites

- **Python** 3.10+
- **Node.js** 18+ and **npm**
- **Redis** server
- **OpenAI API key**
- A browser with Web Speech API support (e.g., Chrome or Edge)

## 2. Install and Run Redis

### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
```

### macOS (Homebrew)
```bash
brew install redis
brew services start redis
```

Verify Redis is running:
```bash
redis-cli ping
# Expected output: PONG
```

## 3. Configure the OpenAI API Key & Environment

Create `backend/.env` from `backend/.env.example`:
```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and set your OpenAI API key:
```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

## 4. Install Backend Dependencies & Start FastAPI

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

## 5. Install Frontend Dependencies & Start React

In a new terminal:
```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

The dashboard will be available at `http://localhost:5173`.

## 6. API Endpoint Examples

### Create Task from Voice Transcript
```bash
curl -X POST http://localhost:8000/tasks/voice \
  -H "Content-Type: application/json" \
  -d '{"transcript": "Assign Rahul to complete API integration by Friday with high priority."}'
```

### List All Tasks
```bash
curl http://localhost:8000/tasks
```

### Get a Task by ID
```bash
curl http://localhost:8000/tasks/<task_id>
```
