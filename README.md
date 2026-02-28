# AI-Based Interview Practice System

This is a Full Stack AI-Based Interview Practice System designed to simulate real-time interviews, capture user speech, and evaluate answers using natural language processing (NLP).

## Features
- **Frontend**: Premium UI built with HTML, CSS (modern aesthetics, glassmorphism), and JavaScript. Includes built-in Web Speech API integration for real-time speech-to-text.
- **Backend**: High-performance FastAPI backend in Python.
- **NLP Evaluation**: Uses TextBlob for baseline sentiment and structural analysis, providing instant automated feedback and scoring.
- **Database**: SQLite database with SQLAlchemy ORM to track interview sessions and store questions.

## Setup Instructions

### 1. Backend Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   # On Windows
   .\venv\Scripts\Activate.ps1
   # On Mac/Linux
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the development server:
   ```bash
   uvicorn main:app --reload
   ```
   The API will be running at `http://localhost:8000`. You can view the automated OpenAPI documentation at `http://localhost:8000/docs`.

### 2. Frontend Setup
1. Since it's built with Vanilla HTML/JS, you can simply open the `frontend/index.html` file in your preferred web browser. It is recommended to use Chrome or Edge for full Web Speech API support.
2. Alternatively, serve it using any local HTTP server (e.g. VS Code Live Server extension) or Python's built-in tool:
   ```bash
   cd frontend
   python -m http.server 3000
   ```
   Then navigate to `http://localhost:3000`.

## Usage
1. Make sure the backend FastAPI application is running.
2. Open the frontend application in your browser.
3. Allow the browser to access your microphone when prompted.
4. Click "Start Mock Interview".
5. Click the Microphone icon to record an answer, speak, and click it again to stop.
6. Click "Submit" to send your transcript to the backend for evaluation.
7. Receive instantaneous feedback!
