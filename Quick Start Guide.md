# Quick Start Guide — v2

## Overview

This guide gets you up and running with the Wealth & Trading Analytics Platform v2 in ~10 minutes.

**What's new in v2:** Role-based access (Client / Relationship Manager), RM Dashboard, Client Management, and a full Proposal system.

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or SQLite for quick setup)
- Git
- Terminal / command prompt

---

## Installation

### Method 1: Docker (Fastest)

```bash
git clone https://github.com/priyanshu241/Wealth-and-Trading-Analytics-Platform.git
cd wealth-platform

docker-compose up -d

docker-compose ps
```

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000/docs`

If this works, skip to **First Use** below.

---

### Method 2: Manual Setup

#### Step 1: Backend

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

Edit `backend/.env`:

```env
DEBUG=True
SECRET_KEY=change-this-to-a-secure-random-string-minimum-32-characters
DATABASE_URL=sqlite:///./wealth_platform.db
DEMO_MODE=True
```

Start the server:

```bash
uvicorn app.main:app --reload
```

Backend runs at `http://127.0.0.1:8000`

#### Step 2: Frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`

---

## Database Setup

### SQLite (Simplest — no extra setup)

Use `DATABASE_URL=sqlite:///./wealth_platform.db` in `.env`. The file is created automatically.

### PostgreSQL

```bash
psql -U postgres
CREATE DATABASE wealth_platform;
\q
```

Update `.env`:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/wealth_platform
```

---

## First Use

1. Open `http://localhost:5173`
2. Click **Sign up**
3. Choose your role:
   - **Client** — for individual investors
   - **Relationship Manager** — for wealth managers managing multiple clients
4. Fill in registration details and submit
5. You'll be redirected to the appropriate dashboard based on your role

---

## Client Workflow

### 1. Add Your First Holding

1. Go to **Portfolio**
2. Click **Add Holding**
3. Fill in:
   - Asset Type (Equity, MF, Crypto, etc.)
   - Symbol (e.g., `RELIANCE`)
   - Asset Name
   - Quantity
   - Average Buy Price
   - Exchange (NSE/BSE)
4. Click **Add Holding**

### 2. View Dashboard

- See total invested vs current value
- Today's P&L
- Asset allocation pie chart
- Top gainers and losers
- Diversification score

### 3. Set Financial Goals

1. Go to **Goals**
2. Click **Add Goal**
3. Enter goal name, target amount, target date, expected return rate
4. The platform auto-calculates required monthly SIP

### 4. View Analytics

- XIRR and CAGR
- Absolute and percentage returns
- Investment summary

### 5. View Proposals from RM

1. Go to **Proposals** (in sidebar)
2. See all pending proposals from your assigned RM
3. Review symbol, quantity, price, reason
4. Click **Approve** or **Reject**
5. Approved proposals automatically update your portfolio

---

## Relationship Manager (RM) Workflow

### 1. RM Dashboard

After login you land on the **RM Dashboard** showing:
- Total clients and AUM
- Pending proposal approvals
- Top performers
- Clients needing attention

### 2. Manage Clients

Go to **Clients**:

**Create a new client:**
1. Click **New Client**
2. Fill in name, email, username, password
3. Client account is created and auto-assigned to you

**Assign an existing client:**
1. Click **Assign Existing Client**
2. Enter the client's user ID
3. Client is now linked to your account

**Unassign a client:**
- Click the unassign icon next to any client in the table

### 3. View Client Portfolio

1. Click the **eye icon** next to any client
2. View their holdings, total invested, current value, returns
3. Click **Propose Change** to send a recommendation

### 4. Create a Proposal

Fill in:
- **Change Type:** Buy / Sell / Rebalance
- **Product Type:** CNC (Delivery), MIS (Intraday), Futures, Options
- **Symbol:** e.g., `RELIANCE`
- **Quantity** and **Price**
- **Target Allocation %** (optional)
- **Reason:** Why you're recommending this

Click **Send Proposal** — the client receives it instantly.

### 5. Track Proposals

Go to **Proposals** in the RM sidebar to see all proposals you've sent with statuses: `pending`, `approved`, `rejected`, `executed`.

---

## Demo Mode vs Live Mode

| | Demo Mode | Live Mode |
|---|---|---|
| Market data | Simulated (randomized) | Real-time from Kotak API |
| Setup required | None | Kotak API credentials |
| Default | ✅ Yes | ❌ No |

To switch to live mode, add Kotak credentials to `.env` and set `DEMO_MODE=False`:

```env
KOTAK_API_KEY=your_api_key
KOTAK_API_SECRET=your_api_secret
KOTAK_ACCESS_TOKEN=your_access_token
KOTAK_USER_ID=your_user_id
KOTAK_CONSUMER_KEY=your_consumer_key
KOTAK_CONSUMER_SECRET=your_consumer_secret
DEMO_MODE=False
```

Restart the backend after changes.

---

## Verification

```bash
# Backend health check
curl http://localhost:8000/health
# Expected: {"status": "healthy"}
```

API docs: `http://localhost:8000/docs`

---

## Common Issues

### Port Already in Use

```bash
# Backend on different port
uvicorn app.main:app --reload --port 8001

# Frontend: edit server.port in vite.config.js
```

### Database Connection Failed

- Check PostgreSQL is running
- Verify `DATABASE_URL` in `.env`
- Switch to SQLite for quick fix

### ModuleNotFoundError (Backend)

```bash
# Ensure venv is active, then:
pip install -r requirements.txt
```

### npm Install Errors

```bash
rm -rf node_modules package-lock.json
npm install
```

### PowerShell: venv not activating

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```

### RM gets 403 on client endpoints

Make sure you registered with role `relationship_manager`, not `client`. Roles cannot be changed after registration.

### Proposal not updating portfolio

Ensure the proposal status goes to `executed` (not just `approved`). Check backend logs for errors in the buy/sell execution logic.

---

## Stopping Services

**Docker:**
```bash
docker-compose down
```

**Manual:**
- `Ctrl+C` in each terminal
- `deactivate` to exit Python venv

---

## Production Checklist

- [ ] Set a strong `SECRET_KEY` (32+ random chars)
- [ ] Set `DEBUG=False`
- [ ] Use PostgreSQL (not SQLite)
- [ ] Configure HTTPS
- [ ] Set up reverse proxy (nginx)
- [ ] Implement rate limiting
- [ ] Schedule regular DB backups

---

## Summary

After setup you'll have:

- Backend on port 8000
- Frontend on port 5173
- Database running
- Ability to register as **Client** or **Relationship Manager**
- Full portfolio tracking, analytics, goals, and RM proposal workflow ready to use