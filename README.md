# Marketing Analytics Dashboard

A comprehensive Marketing Mix Modeling (MMM) solution with real-time analytics, budget optimization, and interactive data visualization.

## 🚀 Features

- **Real-time Analytics Dashboard**: Interactive charts for spend analysis, ROI tracking, and conversion monitoring
- **Marketing Mix Modeling**: Advanced MMM with adstock, saturation, and efficiency calculations
- **Budget Optimization**: AI-powered budget allocation recommendations
- **Multi-channel Analysis**: Support for Facebook, Google Search, Instagram, YouTube, TV, OOH, and Paper Media
- **PostgreSQL Integration**: Efficient data storage and retrieval with optimized queries
- **Responsive UI**: Modern dashboard built with Next.js 15+ and Shadcn UI components

## 📊 Dashboard Components

### Analytics Dashboard
- **Summary Metrics**: Total spend, impressions, conversions, and ROI with period-over-period changes
- **Weekly Conversion Trends**: Track conversion rates and total conversions over time
- **Channel Performance**: ROI analysis, efficiency metrics (ROAS, CPA, CPL, CPC, CTR)
- **Spend Analysis**: Channel-wise spend distribution and contribution analysis
- **Adstock Visualization**: Exponential decay curves and media carryover effects
- **Response Curves**: Channel dynamics and performance optimization insights

### Budget Optimizer
- **Smart Allocation**: AI-driven budget recommendations based on ROI efficiency
- **Scenario Planning**: Compare current vs. optimized budget distributions
- **Performance Metrics**: Expected ROI, conversions, revenue projections
- **Visual Comparisons**: Side-by-side allocation charts and performance forecasts

## 🏗️ Architecture

```
marketing-analytics/
├── frontend/           # Next.js 15+ Dashboard
│   ├── app/           # App Router pages
│   ├── components/    # Reusable UI components
│   └── hooks/         # Custom React hooks
├── backend/           # FastAPI Server
│   ├── server.py      # Main API server
│   ├── db_processor.py # PostgreSQL data processor
│   └── setup_db.py    # Database initialization
└── modelling/         # MMM Models & Data
    ├── models/        # MMM implementations
    └── data/          # Source datasets
```

## 🛠️ Technology Stack

### Frontend
- **Next.js 15+**: React framework with App Router
- **TypeScript**: Type-safe development
- **Shadcn UI**: Modern component library
- **Recharts**: Interactive data visualization
- **Tailwind CSS**: Utility-first styling

### Backend
- **FastAPI**: High-performance Python API framework
- **PostgreSQL**: Robust relational database
- **Pandas & NumPy**: Data processing and analysis
- **Uvicorn**: ASGI server for production

### Analytics
- **Marketing Mix Modeling**: Custom MMM implementation
- **Adstock Modeling**: Media carryover effect analysis
- **Budget Optimization**: ROI-based allocation algorithms

## 📋 Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.8+
- **PostgreSQL** 15+
- **Git**

### macOS Setup
```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install PostgreSQL
brew install postgresql@15
brew services start postgresql@15
```

### Linux/Ubuntu Setup
```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

Run the automated setup script that handles everything:

```bash
# Clone the repository
git clone <repository-url>
cd marketing-analytics

# Run automated setup
python setup.py
```

The script will:
- ✅ Install all Python dependencies
- ✅ Install all Node.js dependencies  
- ✅ Set up PostgreSQL database
- ✅ Load sample data
- ✅ Start both backend and frontend servers

### Option 2: Manual Setup

#### 1. Clone Repository
```bash
git clone <repository-url>
cd marketing-analytics
```

#### 2. Backend Setup
```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up PostgreSQL database
python setup_db.py

# Start the FastAPI server
python server.py
```

The backend will be available at `http://localhost:5001`

#### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 🗄️ Database Setup

### PostgreSQL Configuration

The application uses PostgreSQL with the following default settings:
- **Host**: `localhost`
- **Port**: `5432`
- **Database**: `marketing_analytics`
- **User**: Your system username (auto-detected)

### Data Schema

The main table `marketing_data` contains:
- `week`: Date of the marketing activity
- `channel_type`: Digital/Traditional
- `platform`: Facebook, Google Search, Instagram, etc.
- `country`: Geographic market
- `cost`: Marketing spend
- `impressions`: Ad impressions
- `clicks`: Click-through events
- `sales`: Revenue generated
- `is_promotional`: Boolean promotional flag
- `promotion_type`: Type of promotion

### Sample Data

The system includes comprehensive sample data from `modelling/models/SRD_FINAL.csv` with:
- **17,934 rows** of marketing data
- **7 marketing channels** across multiple countries
- **2+ years** of historical data
- **Multiple promotional campaigns**

## 🔌 API Documentation

### Analytics Endpoints

#### GET `/api/analytics/summary`
Returns overall performance metrics with period-over-period changes.

**Response:**
```json
{
  "totalSpend": 2450000.50,
  "totalImpressions": 15600000,
  "totalConversions": 892000,
  "averageROI": 2.45,
  "spendChange": 12.5,
  "impressionsChange": 8.2,
  "conversionsChange": 15.3,
  "roiChange": 5.1
}
```

#### GET `/api/analytics/conversion-trend`
Weekly conversion trends and rates.

**Response:**
```json
[
  {
    "date": "2022-01-02",
    "conversions": 391602,
    "conversionRate": 4.07,
    "revenue": 1592774.9
  }
]
```

#### GET `/api/analytics/roi-by-channel`
ROI performance by marketing channel.

#### GET `/api/analytics/efficiency-metrics`
Channel efficiency metrics (ROAS, CPA, CPL, CPC, CTR).

#### GET `/api/analytics/adstock/{channel}`
Adstock decay curves and parameters for a specific channel.

#### GET `/api/analytics/channel-dynamics/{channel}`
Performance dynamics over time for a specific channel.

### Optimization Endpoints

#### POST `/api/optimization/run`
Runs budget optimization algorithm.

**Request:**
```json
{
  "budget": 1000000,
  "timeHorizon": "monthly",
  "constraints": {
    "minSpendPerChannel": 10000,
    "maxSpendPerChannel": 500000
  }
}
```

**Response:**
```json
{
  "optimizedSpend": {
    "Facebook": 280000,
    "Google Search": 350000,
    "Instagram": 200000
  },
  "performanceMetrics": {
    "expectedROI": 2.8,
    "expectedConversions": 25000,
    "expectedRevenue": 2800000
  }
}
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory for custom configuration:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=marketing_analytics
DB_USER=your_username

# API Configuration
API_HOST=0.0.0.0
API_PORT=5001

# CORS Settings
CORS_ORIGINS=["http://localhost:3000"]
```

### Advanced Settings

#### PostgreSQL Optimization
For better performance with large datasets:

```sql
-- Increase shared_buffers (in postgresql.conf)
shared_buffers = 256MB

-- Optimize for analytics workloads
work_mem = 64MB
effective_cache_size = 1GB
```

#### Frontend Configuration
Modify `frontend/next.config.js` for custom settings:

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  env: {
    BACKEND_URL: process.env.BACKEND_URL || 'http://localhost:5001'
  }
}
```

## 🚀 Deployment

### Production Deployment

#### Backend (FastAPI)
```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker server:app --bind 0.0.0.0:5001
```

#### Frontend (Next.js)
```bash
# Build for production
npm run build

# Start production server
npm start
```

### Docker Deployment

```dockerfile
# Backend Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "5001"]
```

```dockerfile
# Frontend Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci --only=production
COPY frontend/ .
RUN npm run build
CMD ["npm", "start"]
```

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
python -m pytest tests/
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

### API Testing
Use the provided Postman collection or curl commands:

```bash
# Test summary endpoint
curl http://localhost:5001/api/analytics/summary

# Test optimization
curl -X POST http://localhost:5001/api/optimization/run \
  -H "Content-Type: application/json" \
  -d '{"budget": 1000000, "timeHorizon": "monthly"}'
```

## 🐛 Troubleshooting

### Common Issues

#### PostgreSQL Connection Error
```bash
# Check if PostgreSQL is running
brew services list | grep postgresql  # macOS
sudo systemctl status postgresql      # Linux

# Restart PostgreSQL
brew services restart postgresql@15   # macOS
sudo systemctl restart postgresql     # Linux
```

#### Port Already in Use
```bash
# Find and kill process using port 5001
lsof -ti:5001 | xargs kill -9

# Or use a different port
uvicorn server:app --port 5002
```

#### Database Setup Issues
```bash
# Reset database
cd backend
python setup_db.py --reset

# Check database connection
psql -h localhost -U $(whoami) -d marketing_analytics -c "\dt"
```

#### Frontend Build Errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Check Node.js version
node --version  # Should be 18+
```

### Logs and Debugging

#### Backend Logs
```bash
# View server logs with debug level
python server.py --log-level debug
```

#### Frontend Logs
```bash
# Development mode shows detailed logs
npm run dev

# Check browser console for client-side errors
```

#### Database Logs
```bash
# macOS
tail -f /opt/homebrew/var/log/postgresql@15.log

# Linux
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

## 📈 Performance Optimization

### Database Indexing
```sql
-- Add indexes for common queries
CREATE INDEX idx_marketing_data_week ON marketing_data(week);
CREATE INDEX idx_marketing_data_platform ON marketing_data(platform);
CREATE INDEX idx_marketing_data_country ON marketing_data(country);
```

### Backend Caching
The application includes intelligent caching for:
- Summary calculations
- Channel performance metrics
- Adstock parameters

### Frontend Optimization
- React component memoization
- Efficient data fetching with custom hooks
- Optimized chart rendering with Recharts

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use TypeScript for all frontend code
- Write tests for new features
- Update documentation for API changes

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙋‍♂️ Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section above
- Review the API documentation

## 🗺️ Roadmap

- [ ] Real-time data streaming
- [ ] Advanced MMM models (Bayesian, ML-based)
- [ ] Multi-market analysis
- [ ] Custom attribution models
- [ ] Advanced forecasting
- [ ] Integration with major ad platforms
- [ ] Automated reporting
- [ ] Mobile app support

---

**Built with ❤️ for modern marketing analytics**