# Wealth & Trading Analytics Platform — v2

A comprehensive full-stack web application for portfolio management, real-time market tracking, investment analytics, and **relationship manager (RM) workflows**. Built with modern technologies to provide institutional-grade financial tools for individual investors and wealth managers.

---

## What's New in v2

- **Role-Based Access Control** — Users register as either `client` or `relationship_manager`
- **RM Dashboard** — Dedicated dashboard for RMs to monitor all clients, AUM, and performance
- **Client Management** — RMs can create new clients, assign/unassign existing clients
- **Proposal System** — RMs can propose buy/sell/rebalance changes to client portfolios; clients approve or reject
- **Client Proposals Page** — Clients see all pending/reviewed proposals from their RM
- **Portfolio Execution on Approval** — When a client approves a proposal, the portfolio is updated automatically
- **Audit Trail** — Every proposal carries RM signature, client signature, timestamps for proposed/reviewed/executed

---

## Key Features

### Portfolio Management
- Multi-asset support: Equities, Mutual Funds, Cryptocurrency, Fixed Deposits, Gold, Bonds, ETFs
- Real-time portfolio valuation with live market prices
- Automatic synchronization with Kotak Securities demat account
- Transaction history tracking with buy/sell records
- Asset allocation visualization

### Analytics & Performance
- XIRR (Extended Internal Rate of Return) calculation
- CAGR (Compound Annual Growth Rate) analysis
- Risk-adjusted metrics: Sharpe Ratio, Beta, Alpha
- Portfolio diversification scoring
- Benchmark comparison against Nifty 50, Sensex, Gold
- Concentration risk analysis

### Goal Planning
- Create and track multiple financial goals
- Automated SIP (Systematic Investment Plan) calculation
- Goal progress monitoring with on-track/off-track status
- Target date tracking

### Relationship Manager (RM) Features *(New in v2)*
- RM Dashboard: total clients, AUM, top performers, underperformers, pending approvals
- Create client accounts directly from RM interface
- Assign or unassign existing clients
- View any client's full portfolio
- Propose buy/sell/rebalance changes with symbol, quantity, price, reason
- Track all proposals and their statuses (pending → approved/rejected → executed)

### Client Features *(Enhanced in v2)*
- View proposals from assigned RM
- Approve or reject proposals with one click
- Portfolio auto-updates on proposal approval

### Market Data
- Live market indices: Nifty 50, Sensex, Bank Nifty
- Real-time price updates for holdings
- Demo mode with simulated data (no API credentials needed)

---

## Technology Stack

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL 15 / SQLite
- **ORM:** SQLAlchemy 2.0
- **Authentication:** JWT with pbkdf2_sha256 password hashing
- **API Integration:** Kotak Securities REST API
- **Calculations:** NumPy, SciPy
- **Server:** Uvicorn ASGI

### Frontend
- **Framework:** React 18
- **Build Tool:** Vite 5
- **Routing:** React Router v6
- **Styling:** Tailwind CSS 3
- **HTTP Client:** Axios
- **Charts:** Recharts
- **Icons:** Lucide React

### DevOps
- **Containerization:** Docker & Docker Compose
- **Config Management:** python-dotenv

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or SQLite for dev)
- Docker & Docker Compose (optional)

---

## Installation

### Docker (Recommended)

```bash
git clone https://github.com/priyanshu241/Wealth-and-Trading-Analytics-Platform.git
cd wealth-platform
docker-compose up -d
```

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

### Manual Setup

#### Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env with your settings

uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## Configuration

### Backend `.env`

```env
DEBUG=True
SECRET_KEY=<your-secret-key-minimum-32-characters>
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/wealth_platform
DEMO_MODE=True

# Kotak Securities API (optional for live mode)
KOTAK_API_KEY=
KOTAK_API_SECRET=
KOTAK_ACCESS_TOKEN=
KOTAK_USER_ID=
KOTAK_CONSUMER_KEY=
KOTAK_CONSUMER_SECRET=
```

For SQLite (development):
```env
DATABASE_URL=sqlite:///./wealth_platform.db
```

---

## User Roles

### Client
- Register with role: `client`
- Access: Dashboard, Portfolio, Goals, Analytics, Proposals (from RM)
- Can approve or reject RM proposals

### Relationship Manager (RM)
- Register with role: `relationship_manager`
- Access: RM Dashboard, Client Management, Proposals tracker
- Can create/assign clients, view their portfolios, propose changes

> **Note:** Role is selected at registration time. It cannot be changed after account creation.

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register (client or RM) |
| POST | `/api/auth/login/json` | Login |
| GET | `/api/auth/me` | Current user info |

### Portfolio
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/portfolio/holdings` | List holdings |
| POST | `/api/portfolio/holdings` | Add holding |
| DELETE | `/api/portfolio/holdings/{id}` | Delete holding |
| POST | `/api/portfolio/sync-kotak` | Sync from Kotak |
| GET | `/api/portfolio/transactions` | List transactions |

### Analytics
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/dashboard` | Full dashboard |
| GET | `/api/analytics/performance-metrics` | XIRR, CAGR, etc. |
| GET | `/api/analytics/market-indices` | Nifty, Sensex, BankNifty |

### Goals & Alerts
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/goals` | List / create goals |
| GET/POST | `/api/alerts` | List / create alerts |

### RM Endpoints *(New in v2)*
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/rm/dashboard` | RM overview |
| GET | `/api/rm/clients` | List assigned clients |
| POST | `/api/rm/clients` | Create new client |
| PUT | `/api/rm/clients/{id}/assign` | Assign existing client |
| PUT | `/api/rm/clients/{id}/unassign` | Unassign client |
| GET | `/api/rm/clients/{id}/portfolio` | View client portfolio |
| POST | `/api/rm/proposals` | Create proposal |
| GET | `/api/rm/proposals` | List all RM proposals |
| PUT | `/api/rm/proposals/{id}/review` | Client approves/rejects |

### Client Endpoints *(New in v2)*
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/client/proposals` | Client's incoming proposals |

---

## Project Structure

```
wealth-platform/
├── backend/
│   └── app/
│       ├── api/
│       │   ├── auth.py
│       │   ├── portfolio.py
│       │   ├── analytics.py
│       │   ├── goals.py
│       │   ├── alerts.py
│       │   ├── rm.py           # New in v2
│       │   └── client.py       # New in v2
│       ├── core/
│       │   ├── database.py
│       │   ├── security.py
│       │   └── dependencies.py
│       ├── models/
│       │   ├── user.py         # Updated: role, assigned_rm_id
│       │   ├── portfolio.py
│       │   ├── transaction.py
│       │   ├── goal.py
│       │   ├── alert.py
│       │   └── proposed_change.py  # New in v2
│       ├── schemas/
│       │   ├── user.py         # Updated: role, assigned_rm_id fields
│       │   ├── portfolio.py
│       │   ├── transaction.py
│       │   ├── analytics.py
│       │   ├── alert.py
│       │   ├── goal.py
│       │   └── proposal.py     # New in v2
│       ├── services/
│       │   └── kotak_service.py
│       └── utils/
│           └── calculations.py
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── Layout.jsx      # Updated: role-based nav
│       │   └── AddHoldingModal.jsx
│       ├── pages/
│       │   ├── Dashboard.jsx
│       │   ├── Portfolio.jsx
│       │   ├── Goals.jsx
│       │   ├── Analytics.jsx
│       │   ├── Login.jsx       # Updated: role-based redirect
│       │   ├── Register.jsx    # Updated: role selector
│       │   ├── RMDashboard.jsx         # New in v2
│       │   ├── ClientManagement.jsx    # New in v2
│       │   ├── ClientPortfolioView.jsx # New in v2
│       │   ├── Proposals.jsx           # New in v2 (RM view)
│       │   └── ClientProposals.jsx     # New in v2 (client view)
│       ├── context/
│       │   └── AuthContext.jsx # Updated: role in login response
│       └── services/
│           └── api.js
├── docker-compose.yml
└── requirements.txt
```

---

## Security

- Passwords hashed with pbkdf2_sha256
- JWT tokens for stateless auth
- Role-based route protection (RM-only endpoints reject clients)
- API credentials in environment variables
- Use HTTPS + rate limiting in production

---

## Deployment

Compatible with: Railway.app, Render.com, AWS EC2/ECS, DigitalOcean, Heroku.

Docker config included for containerized deployment.

---

## License

MIT License

---

> **Disclaimer:** This project is for educational and portfolio demonstration purposes. Always consult a registered financial advisor before making investment decisions.