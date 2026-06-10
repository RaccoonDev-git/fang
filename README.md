# Anti-Fraud System - Quick Start

## Quick Start (Windows)

Double-click `start.bat` to start both backend and frontend.

Or manually:

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd web-frontend
npm install
npm run serve
```

## Access
- Frontend: http://localhost:8080
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Features
- **Detect**: Upload images or enter text for fraud risk analysis
- **Chat**: Ask questions about fraud prevention

## Troubleshooting

### Backend won't start
1. Check Python 3.10+ is installed
2. Check .env file exists with API key
3. Delete `backend/venv` and reinstall: `pip install -r requirements.txt`

### Frontend can't connect to backend
1. Make sure backend is running on port 8000
2. Check proxy in `vue.config.js` points to `http://127.0.0.1:8000`

### OCR not working
- Install Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki
- Or use text-only detection
