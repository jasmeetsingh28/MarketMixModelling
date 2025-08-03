# Marketing Analytics Dashboard - Project Structure

## 📁 Directory Structure

```
marketing-analytics/
├── 📄 README.md                    # Comprehensive project documentation
├── 🐍 setup.py                     # Automated setup script
├── 🔧 install.sh                   # Quick install script
├── 📋 requirements.txt              # Root project dependencies
├── 📁 backend/                     # FastAPI Backend
│   ├── 🐍 server.py                # Main FastAPI application
│   ├── 🗄️ db_processor.py          # PostgreSQL data processor
│   ├── 🔧 setup_db.py              # Database setup script
│   ├── 📋 requirements.txt         # Backend Python dependencies
│   └── 📁 venv/                    # Python virtual environment (created during setup)
├── 📁 frontend/                    # Next.js Frontend
│   ├── 📁 app/                     # Next.js App Router
│   │   ├── 📁 dashboard/           # Dashboard pages
│   │   │   └── 📄 page.tsx         # Main dashboard page
│   │   ├── 📁 optimizer/           # Budget optimizer pages
│   │   │   └── 📄 page.tsx         # Optimizer page
│   │   ├── 📄 layout.tsx           # Root layout
│   │   ├── 📄 page.tsx             # Home page
│   │   └── 🎨 globals.css          # Global styles
│   ├── 📁 components/              # React components
│   │   ├── 📁 auth/                # Authentication components
│   │   ├── 📁 dashboard/           # Dashboard components
│   │   │   ├── 📁 charts/          # Chart components
│   │   │   │   ├── 📊 adstock-visualization.tsx
│   │   │   │   ├── 📊 channel-dynamics.tsx      # Response Curve
│   │   │   │   ├── 📊 conversion-trend.tsx      # Weekly Conversion Trends
│   │   │   │   ├── 📊 efficiency-metrics.tsx
│   │   │   │   ├── 📊 roi-by-channel.tsx
│   │   │   │   ├── 📊 spend-contribution.tsx
│   │   │   │   └── 📊 spend-per-channel.tsx
│   │   │   ├── 📄 analytics-summary.tsx
│   │   │   └── 📄 dashboard-header.tsx
│   │   ├── 📁 optimizer/           # Optimizer components
│   │   │   ├── 📄 optimizer-inputs.tsx
│   │   │   └── 📄 optimizer-results.tsx
│   │   ├── 📁 layouts/             # Layout components
│   │   │   ├── 📄 dashboard-layout.tsx
│   │   │   └── 📄 sidebar.tsx
│   │   └── 📁 ui/                  # Shadcn UI components
│   ├── 📁 hooks/                   # Custom React hooks
│   │   ├── 🔗 use-dashboard-data.ts
│   │   ├── 🔗 use-optimization-results.ts
│   │   └── 🔗 use-toast.ts
│   ├── 📋 package.json             # Frontend dependencies
│   └── ⚙️ next.config.js           # Next.js configuration
└── 📁 modelling/                   # MMM Models & Data
    ├── 📁 models/                  # MMM implementations
    │   ├── 🧠 meridian_model.py     # Meridian MMM model
    │   ├── 🧠 bayesian_mmm.py       # Bayesian MMM model
    │   ├── 🧠 machine_learning_mmm.py
    │   ├── 🧠 robyn_model.py
    │   └── 📊 SRD_FINAL.csv         # Main dataset (17,934 rows)
    ├── 📁 api/                     # Model API interfaces
    ├── 📁 config/                  # Configuration files
    ├── 📁 data_sources/            # Data connectors
    ├── 📁 pipeline/                # Data pipelines
    └── 📁 scripts/                 # Utility scripts
```

## 🗂️ Key Files Description

### Root Level
- **`setup.py`**: Comprehensive automated setup script with CLI options
- **`install.sh`**: Simple bash wrapper for the Python setup
- **`README.md`**: Complete documentation with installation and usage guides

### Backend (`/backend/`)
- **`server.py`**: FastAPI application with all API endpoints
- **`db_processor.py`**: PostgreSQL data processing and analytics calculations
- **`setup_db.py`**: Database initialization and data loading script
- **`requirements.txt`**: Python dependencies (FastAPI, PostgreSQL, pandas, etc.)

### Frontend (`/frontend/`)
- **`app/`**: Next.js 15+ App Router structure
- **`components/dashboard/charts/`**: Interactive chart components using Recharts
- **`hooks/`**: Custom React hooks for data fetching and state management
- **`package.json`**: Node.js dependencies (Next.js, React, Shadcn UI, etc.)

### Data & Models (`/modelling/`)
- **`models/SRD_FINAL.csv`**: Primary dataset with marketing performance data
- **`models/*.py`**: Various MMM implementations (Meridian, Bayesian, etc.)

## 🔌 API Endpoints Structure

### Analytics Endpoints
```
GET  /api/analytics/summary              # Overall performance metrics
GET  /api/analytics/conversion-trend     # Weekly conversion data
GET  /api/analytics/roi-by-channel       # ROI analysis by channel
GET  /api/analytics/efficiency-metrics   # ROAS, CPA, CPL, CPC, CTR
GET  /api/analytics/spend-per-channel    # Spend distribution over time
GET  /api/analytics/spend-contribution   # Channel contribution analysis
GET  /api/analytics/adstock/{channel}    # Adstock curves and parameters
GET  /api/analytics/channel-dynamics/{channel}  # Channel performance metrics
```

### Optimization Endpoints
```
POST /api/optimization/run               # Budget optimization algorithm
```

## 🗄️ Database Schema

### Primary Table: `marketing_data`
```sql
CREATE TABLE marketing_data (
    week DATE,
    channel_type VARCHAR(20),
    platform VARCHAR(50),
    country VARCHAR(50),
    cost DECIMAL(12,2),
    impressions BIGINT,
    clicks BIGINT,
    sales DECIMAL(12,2),
    is_promotional BOOLEAN,
    promotion_type VARCHAR(50)
);
```

### Key Indexes
```sql
CREATE INDEX idx_marketing_data_week ON marketing_data(week);
CREATE INDEX idx_marketing_data_platform ON marketing_data(platform);
CREATE INDEX idx_marketing_data_country ON marketing_data(country);
```

## 🚀 Setup Process Flow

1. **System Dependencies**: PostgreSQL, Node.js installation
2. **Python Environment**: Virtual environment creation and dependency installation
3. **Frontend Setup**: Node.js dependencies installation
4. **Database Setup**: PostgreSQL database creation and data loading
5. **Server Startup**: Backend and frontend servers launch

## 🎯 Component Relationships

```
Frontend Dashboard
    ↓ (HTTP Requests)
Backend FastAPI Server
    ↓ (SQL Queries)
PostgreSQL Database
    ↑ (Contains)
Marketing Data (SRD_FINAL.csv)
```

## 🔄 Data Flow

```
CSV Data → PostgreSQL → db_processor.py → FastAPI → React Components → Charts
```

This structure provides a clear separation of concerns with:
- **Backend**: Data processing and API services
- **Frontend**: User interface and data visualization
- **Database**: Efficient data storage and retrieval
- **Models**: Advanced analytics and optimization algorithms