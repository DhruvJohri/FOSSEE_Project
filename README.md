# Chemical Equipment Parameter Visualizer (Hybrid Web + Desktop App)

This project provides a shared Django REST API that powers both a React web dashboard and a PyQt5 desktop application for uploading and analyzing chemical equipment CSV datasets.

# Video Links
Part 1- https://www.loom.com/share/388e5c8b89b44158805f1b4339943733
Part 2- https://www.loom.com/share/04f7d7bfa8eb4b34a489d828e7a94ec9

## Features
- CSV upload from web and desktop clients
- Summary statistics (count, averages, type distribution)
- Charts with Chart.js (web) and Matplotlib (desktop)
- Stores the latest 5 datasets
- PDF report generation from the backend
- DRF Token authentication

## Project Structure
- `backend/` Django + DRF API
- `web/` React + Chart.js dashboard
- `desktop/` PyQt5 + Matplotlib desktop client

## Sample Data
Place `sample_equipment_data.csv` in the repo root for quick testing and demo runs.

## Backend Setup
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Obtain an API token:
```bash
curl -X POST http://127.0.0.1:8000/api/token/ -d "username=YOUR_USER&password=YOUR_PASS"
```

## Web App Setup
```bash
cd web
npm install
npm run dev
```

Paste the token into the web UI and upload a CSV.

## Desktop App Setup
```bash
cd desktop
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Enter the API base URL and token (or use username/password to fetch the token) and upload a CSV.

## API Endpoints
- `POST /api/upload/` (multipart with `file`)
- `GET /api/summary/latest/`
- `GET /api/summary/history/`
- `GET /api/equipment/<dataset_id>/`
- `GET /api/report/<dataset_id>/`
- `POST /api/token/`

## Notes
- The backend keeps only the latest 5 datasets.
- Set `VITE_API_BASE_URL` if your backend runs elsewhere.
