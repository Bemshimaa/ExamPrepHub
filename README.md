# ExamPrep Hub

A full-stack study tracker app built to learn:
- **React Native** (mobile frontend)
- **Python Flask** (REST API backend)
- **SQLite** (SQL database with JOINs and GROUP BY)
- **AJAX / fetch()** (async communication between app and backend)

## Project Structure

```
ExamPrepHub/
├── backend/
│   ├── app.py          ← Flask REST API (GET, POST, PATCH, DELETE)
│   ├── database.py     ← SQLite setup with FOREIGN KEY relationships
│   └── examprep.db     ← Auto-created when server starts (gitignored)
└── mobile/             ← React Native (Expo) app — coming soon
```

## Running the Backend

```bash
cd backend
pip install flask flask-cors
python app.py
```

Server runs at: `http://localhost:5000`

## API Endpoints

| Method | URL | What it does |
|---|---|---|
| GET | `/topics` | Get all study topics |
| POST | `/topics` | Add a new topic |
| PATCH | `/topics/<id>` | Update topic status |
| DELETE | `/topics/<id>` | Delete a topic |
| POST | `/scores` | Save a quiz score |
| GET | `/stats` | Get stats (JOIN + GROUP BY) |
