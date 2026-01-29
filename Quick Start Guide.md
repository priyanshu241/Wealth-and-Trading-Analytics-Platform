# Quick Start Guide

## Overview

This guide will help you set up and run the Wealth & Trading Analytics Platform on your local machine in approximately 10 minutes.

## Prerequisites Check

Before starting, ensure you have:
- Python 3.11 or higher
- Node.js 18 or higher
- PostgreSQL 15+ (or use SQLite for quick setup)
- Git
- A terminal/command prompt

## Installation Methods

Choose one of the following methods:

### Method 1: Docker Setup (Fastest)

```bash
# Clone repository
git clone <repository-url>
cd wealth-platform

# Start all services
docker-compose up -d

# Check if services are running
docker-compose ps

# Access application
# Frontend: http://localhost:5173
# Backend: http://localhost:8000/docs
```

If successful, skip to "First Use" section below.

### Method 2: Manual Setup

#### Step 1: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
```

Edit `backend/.env` file:
```env
DEBUG=True
SECRET_KEY=change-this-to-a-secure-random-string-minimum-32-characters
DATABASE_URL=sqlite:///./wealth_platform.db
DEMO_MODE=True
```

Start backend server:
```bash
uvicorn app.main:app --reload
```

Backend should now be running at `http://127.0.0.1:8000`

#### Step 2: Frontend Setup

Open a new terminal window:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend should now be running at `http://localhost:5173`

## Database Setup

### Using SQLite (Simplest)

No additional setup required. The database file will be created automatically when the backend starts.

### Using PostgreSQL

```bash
# Start PostgreSQL service
# Then create database

psql -U postgres
CREATE DATABASE wealth_platform;
\q
```

Update `backend/.env`:
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/wealth_platform
```

## First Use

1. Open browser and navigate to `http://localhost:5173`
2. Click "Sign up" to create a new account
3. Fill in registration details
4. Log in with your credentials

## Adding Your First Investment

1. Navigate to "Portfolio" section
2. Click "Add Holding" button
3. Fill in details:
   - Asset Type: Select type (Equity, Mutual Fund, etc.)
   - Symbol: Stock ticker or fund code
   - Name: Full name of the asset
   - Quantity: Number of units held
   - Average Buy Price: Price per unit (not total amount)
   - Exchange: NSE/BSE/Other

4. Click "Add Holding"
5. View your portfolio with live prices (demo mode) or real prices (if Kotak API configured)

## Exploring Features

### Dashboard
- View overall portfolio performance
- See total invested vs current value
- Check today's profit/loss
- Analyze asset allocation

### Analytics
- Review XIRR and CAGR calculations
- View performance metrics
- Compare against market benchmarks

### Goals
- Set financial targets
- Calculate required monthly investments
- Track progress toward goals

## Configuration Options

### Demo Mode vs Live Mode

**Demo Mode (Default):**
- Uses simulated market data
- Safe for testing
- No API credentials required

**Live Mode:**
- Requires Kotak Securities API credentials
- Real-time market data
- Set `DEMO_MODE=False` in `.env`

### Kotak Securities API Setup

1. Register at Kotak Securities Developer Portal
2. Create an application
3. Obtain API credentials
4. Update `backend/.env`:
```env
KOTAK_API_KEY=your_api_key
KOTAK_API_SECRET=your_api_secret
KOTAK_ACCESS_TOKEN=your_access_token
KOTAK_USER_ID=your_user_id
KOTAK_CONSUMER_KEY=your_consumer_key
KOTAK_CONSUMER_SECRET=your_consumer_secret
DEMO_MODE=False
```
5. Restart backend server

## Verification Steps

### Backend Health Check

```bash
# Test backend is running
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy"}
```

### Frontend Access

Open `http://localhost:5173` in browser. You should see the login page.

### API Documentation

Visit `http://localhost:8000/docs` to view interactive API documentation.

## Common Issues and Solutions

### Port Already in Use

**Error:** Address already in use

**Solution:**
```bash
# Change port in backend
uvicorn app.main:app --reload --port 8001

# Change port in frontend (vite.config.js)
server: { port: 3000 }
```

### Database Connection Failed

**Error:** Could not connect to database

**Solution:**
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Or switch to SQLite for quick setup

### Module Not Found (Backend)

**Error:** ModuleNotFoundError

**Solution:**
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Dependencies Installation Failed (Frontend)

**Error:** npm install errors

**Solution:**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Virtual Environment Not Activating

**Windows PowerShell:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```

**Git Bash on Windows:**
```bash
source venv/Scripts/activate
```

## Development Workflow

### Making Changes

**Backend changes:**
- Edit files in `backend/app/`
- Server auto-reloads (if using --reload flag)
- No restart needed

**Frontend changes:**
- Edit files in `frontend/src/`
- Vite auto-reloads in browser
- No restart needed

### Testing Locally

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Stopping Services

**Docker:**
```bash
docker-compose down
```

**Manual setup:**
- Press Ctrl+C in each terminal window
- Deactivate virtual environment: `deactivate`

## Next Steps

After successful setup:

1. Explore all features (Dashboard, Portfolio, Goals, Analytics)
2. Review API documentation at `/docs`
3. Add multiple holdings to see analytics
4. Create financial goals and track progress
5. Configure Kotak API for real market data (optional)

## Getting Help

If you encounter issues:

1. Check error logs in terminal
2. Review this guide's troubleshooting section
3. Verify all prerequisites are installed
4. Check that both backend and frontend are running
5. Open an issue in the repository with error details

## Production Deployment

For deploying to production:

1. Update `SECRET_KEY` in `.env` to a secure random string
2. Set `DEBUG=False`
3. Use PostgreSQL instead of SQLite
4. Configure HTTPS
5. Set up reverse proxy (nginx)
6. Implement rate limiting
7. Regular database backups

Refer to deployment documentation for platform-specific instructions.

## Summary

You should now have:
- Backend running on port 8000
- Frontend running on port 5173
- Database configured and accessible
- User account created
- First investment added

The platform is ready for use. Explore the features and customize as needed.