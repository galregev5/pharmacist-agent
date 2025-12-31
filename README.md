# AI Pharmacist Agent (Home Assignment)

This project implements a lightweight Flask + Streamlit setup for an AI-powered pharmacist assistant. The backend remains stateless and uses SQLite for medication, user, and interaction data. The frontend will keep chat state in Streamlit session state and call the backend via HTTP.

## Quickstart

1. Create and activate a Python 3.10+ environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize the SQLite database with seed data:
   ```bash
   python scripts/init_db.py
   ```
4. Run backend + frontend locally (two terminals or `bash` background):
   ```bash
   # Terminal 1
   python backend/app.py

   # Terminal 2
   streamlit run frontend/streamlit_app.py --server.port=8501 --server.address=0.0.0.0
   ```
5. Open Streamlit at http://localhost:8501 and chat.

6. Run tests:
   ```bash
   pytest
   ```

### Docker (single container)

Build and run the combined services:
```bash
docker build -t pharmacy-agent .
docker run -p 8000:8000 -p 8501:8501 --env OPENAI_API_KEY=your_key pharmacy-agent
```

## Structure (in progress)
- backend/: Flask API + tools
- frontend/: Streamlit UI
- scripts/: utilities (DB init)
- data/: persisted SQLite database
- docker/: container setup
