# Wealth & Trading Analytics Platform

A comprehensive full-stack web application for portfolio management, real-time market tracking, and investment analytics. Built with modern technologies to provide institutional-grade financial analysis tools for individual investors.

## Overview

This platform enables users to track their investment portfolios across multiple asset classes, analyze performance using industry-standard metrics, and plan financial goals with automated calculations. The system integrates with Kotak Securities API for real-time market data and supports both live and demo modes for testing.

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
- Benchmark comparison against market indices
- Concentration risk analysis

### Goal Planning
- Create and track multiple financial goals
- Automated SIP (Systematic Investment Plan) calculation
- Goal progress monitoring
- Target date tracking with milestone alerts

### Market Data
- Live market indices tracking (Nifty 50, Sensex, Bank Nifty)
- Real-time price updates for holdings
- Historical performance data
- Market movement indicators

### Additional Features
- User authentication with JWT tokens
- Price and portfolio movement alerts
- Customizable reporting and data export
- Responsive design for mobile and desktop

## Technology Stack

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL 15 / SQLite
- **ORM:** SQLAlchemy 2.0
- **Authentication:** JWT with bcrypt password hashing
- **API Integration:** Kotak Securities REST API
- **Calculations:** NumPy, SciPy for financial metrics
- **Server:** Uvicorn ASGI server

### Frontend
- **Framework:** React 18
- **Build Tool:** Vite 5
- **Routing:** React Router v6
- **Styling:** Tailwind CSS 3
- **HTTP Client:** Axios
- **Data Visualization:** Recharts
- **Icons:** Lucide React

### DevOps
- **Containerization:** Docker & Docker Compose
- **Environment:** python-dotenv for configuration
- **Version Control:** Git

## Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- PostgreSQL 15+ (or use SQLite for development)
- Docker and Docker Compose (optional)

## Installation

### Using Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd wealth-platform

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Documentation: http://localhost:8000/docs
```

### Manual Setup

#### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your settings

# Start the server
uvicorn app.main:app --reload
```

#### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Configuration

### Backend Environment Variables

Create a `.env` file in the `backend` directory:

```env
DEBUG=True
SECRET_KEY=<your-secret-key-minimum-32-characters>
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/wealth_platform
DEMO_MODE=True

# Kotak Securities API (optional)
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

### Kotak Securities API Setup

1. Register at Kotak Securities Developer Portal
2. Create an application to receive API credentials
3. Add credentials to `.env` file
4. Set `DEMO_MODE=False` to use live data

Note: Demo mode uses simulated market data for testing purposes.

## Database Setup

### PostgreSQL

```bash
# Create database
psql -U postgres
CREATE DATABASE wealth_platform;
\q
```

### SQLite

No additional setup required. Database file will be created automatically.

## Usage

### Initial Setup

1. Start both backend and frontend servers
2. Navigate to `http://localhost:5173`
3. Register a new account
4. Add investment holdings manually or sync from Kotak Securities

### Adding Holdings

- Navigate to Portfolio section
- Click "Add Holding"
- Enter asset details: symbol, quantity, purchase price
- Or use "Sync Kotak" to import from your demat account

### Viewing Analytics

- Dashboard shows portfolio summary and key metrics
- Analytics page displays detailed performance calculations
- Goals section allows creation and tracking of financial objectives

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Main Endpoints

**Authentication:**
- POST `/api/auth/register` - Create new user account
- POST `/api/auth/login` - User login

**Portfolio:**
- GET `/api/portfolio/holdings` - List all holdings
- POST `/api/portfolio/holdings` - Add new holding
- POST `/api/portfolio/sync-kotak` - Sync with Kotak Securities

**Analytics:**
- GET `/api/analytics/dashboard` - Complete analytics overview
- GET `/api/analytics/performance-metrics` - Detailed metrics

**Goals:**
- GET `/api/goals` - List financial goals
- POST `/api/goals` - Create new goal

**Alerts:**
- GET `/api/alerts` - List active alerts
- POST `/api/alerts` - Create new alert

## Project Structure

```
wealth-platform/
├── backend/
│   ├── app/
│   │   ├── api/          # API route handlers
│   │   ├── core/         # Database and security
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   └── utils/        # Helper functions
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API client
│   │   └── context/      # React context
│   ├── package.json
│   └── vite.config.js
└── docker-compose.yml
```

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Building for Production

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend
npm run build
# Serve dist/ folder with nginx or similar
```

## Deployment

The application is deployment-ready for major cloud platforms:

- Railway.app
- Render.com
- AWS EC2/ECS
- DigitalOcean
- Heroku

Docker configuration is included for containerized deployment.

## Security Considerations

- All passwords are hashed using bcrypt
- JWT tokens for stateless authentication
- API credentials stored in environment variables
- HTTPS recommended for production
- Rate limiting should be implemented for production use

## License

MIT License

## Contact

For questions or support, please open an issue in the repository.

---

**Note:** This project is developed for educational and portfolio demonstration purposes. Always consult with financial advisors for investment decisions.