# CivicSphere - Integrated Civic & Society Infrastructure Management

This project implements an AI-assisted civic complaint workflow with a Django backend and React frontend.

## Implemented Features

- Complaint submission pipeline (`POST /api/complaint/`)
  - Input: complaint title + description + optional image
  - Processing:
    - Duplicate detection (SBERT with TF-IDF fallback)
    - Image validation (MobileNetV2 CNN with heuristic fallback)
    - Complaint classification (TF-IDF + Logistic Regression)
    - Technician assignment (rule-based)
    - Work order generation (structured output)
  - Output: full structured complaint response

- Complaint management APIs
  - `GET /api/complaints/` list + filters
  - `GET /api/complaint/{id}/` detailed complaint
  - `PATCH /api/complaint/{id}/status/` status updates

- Validation and assistant APIs
  - `POST /api/validate/duplicate/`
  - `POST /api/validate/image/`
  - `POST /api/chatbot/`

- Frontend (React, Tailwind CSS)
  - UI based on the `lovable/` design (CivicSphere landing: hero, dashboard, multi-step complaint flow, features, analytics, assistant, footer)
  - Complaint form wired to Django APIs (duplicate hint, image validation, submit + work order)
  - Live dashboard table from `GET /api/complaints/`
  - Chatbot panel calling `POST /api/chatbot/`
  - Optional: set `REACT_APP_API_URL` in `frontend/.env` (defaults to `http://127.0.0.1:8000/api`)

## Tech Stack

- Backend: Django, Django REST Framework
- ML: scikit-learn, sentence-transformers (SBERT), TensorFlow (MobileNetV2)
- Frontend: React
- DB: SQLite (default), PostgreSQL-ready configuration path

## Local Setup

1. Create virtual environment and install dependencies:

```bash
pip install -r requirements.txt
```

2. Run database migrations:

```bash
python manage.py migrate
```

3. Start backend:

```bash
python manage.py runserver
```

4. Start frontend:

```bash
cd frontend
npm install
npm start
```

## Notes

- Heavy ML modules (SBERT/TensorFlow) are used when available.
- If those libraries are unavailable in a lightweight environment, the system automatically falls back to safe alternatives so APIs remain usable.
