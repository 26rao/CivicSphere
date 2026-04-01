# CivicSphere Backend

CivicSphere is a Django-based smart civic complaint pipeline platform. It receives civic complaints from users, verifies their authenticity, classifies them into appropriate categories using a TF-IDF + Logistic Regression ML pipeline, automatically assigns the correct municipal technician, and generates a structured work order document for the resolution.

This repository focuses on **Neha's layer** (Core ML pipeline & Backend architecture) with integration points for **Adya's layer** (Duplicate Detection & Image Validation).

## Features
- **RESTful API** for cross-service communication.
- **Automated Text Classification**: Uses scikit-learn to map complaints to one of 6 categories (`Water`, `Garbage`, `Electricity`, `Road`, `Sewage`, `Other`).
- **Dynamic Work Order Generation**: Produces a standardized, instruction-oriented work order for technicians based on extracted keywords and severity.
- **Deterministic Technician Assignment**: Associates complaints with specific municipal roles and contacts.
- **Extensible Validation Pipeline**: Stubbed out for Adya's duplicate checking and image analytics system.

## Setup and Installation

### Prerequisites
- Python 3.10+
- `pip` package manager

### 1. Clone & Environment
```bash
git clone <your-repo-url>
cd civicSphere

# Create and activate a virtual environment
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Ensure `SECRET_KEY` is changed before deploying.

### 4. Database Migrations
Run the initial Django migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Run the Server
```bash
python manage.py runserver
```

## Running Tests
To verify both the API endpoints and the ML components, you can run the provided tests:

1. **Django API Tests**:
   ```bash
   python manage.py test complaints.tests
   ```

2. **ML Pipeline Tests**:
   ```bash
   python test_ml.py
   ```

## Integration: Adya's Layer
The backend is designed to integrate cleanly with additional validation microservices via functions located in `ml/stubs.py`.
- **`check_duplicate(text, image_path)`**: Replaces the local stub with an HTTP request or function import to Adya's duplicate conflict management system.
- **`validate_image(image_path)`**: Replaces the local stub to verify if the uploaded imagery constitutes a real civic issue.

## API Documentation

| Method | Endpoint                      | Description                           | Use case |
|--------|-------------------------------|---------------------------------------|----------|
| POST   | `/api/complaint/`             | Submit new complaint + ML processing  | User App |
| GET    | `/api/complaints/`            | List all complaints (paginated)       | Admin Dashboard |
| GET    | `/api/complaint/<uuid>/`      | Get single complaint document + WO    | Tech App |
| PATCH  | `/api/complaint/<uuid>/status/` | Update complaint status (OPEN etc)    | Tech App |

## Author
* **Neha** - Lead Backend & Core ML Engineer
