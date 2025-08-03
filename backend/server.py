"""
Marketing Analytics Backend Server
Streamlined for performance and stability.
"""

import logging
import os
import sys
from typing import Dict, List, Optional, Any

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Path, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Path Setup ---
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data_processor import DataProcessor

# --- Pydantic Models ---
class OptimizationRequest(BaseModel):
    budget: float = 50000
    timeHorizon: int = 3
    channelConstraints: Dict[str, Any] = {}

# --- Mock Model Classes ---
# These are placeholders. In a real scenario, they would contain complex logic.
class MeridianModel:
    def get_optimized_spend(self):
        return {
            'Facebook': 8000, 'Google Search': 12000, 'Instagram': 6000,
            'LinkedIn': 4000, 'Twitter': 3000
        }
    def train(self, df: pd.DataFrame):
        logger.info(f"Training model with {len(df)} rows of data.")
        pass

# --- FastAPI Application ---
app = FastAPI(
    title="Marketing Analytics API",
    description="A streamlined and performant API for Marketing Mix Modeling.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Globals & State Management ---
# This holds the global instance of our data processor.
data_processor_instance: Optional[DataProcessor] = None

# --- Application Lifecycle Events ---
@app.on_event("startup")
def startup_event():
    """
    On startup, create a single, shared instance of the DataProcessor.
    This is the only time we should be loading the data from disk.
    """
    global data_processor_instance
    logger.info("Server startup: Initializing data processor...")
    try:
        # We assume the server is run from the 'backend' directory's parent
        data_path = 'modelling/models/SRD_FINAL.csv'
        data_processor_instance = DataProcessor(data_path)
        logger.info(f"Data processor loaded successfully with {len(data_processor_instance.df)} rows.")
    except Exception as e:
        logger.error(f"FATAL: Could not load data processor during startup. Error: {e}")
        # The server will start, but will be in a degraded state.
        data_processor_instance = None

# --- Dependency Injection ---
def get_data_processor() -> DataProcessor:
    """
    FastAPI dependency to get the shared DataProcessor instance.
    This ensures that our endpoints don't have to worry about loading data;
    they just use the instance that was created at startup.
    """
    if data_processor_instance is None:
        raise HTTPException(
            status_code=503,
            detail="The data processor is not available. The server may be in a degraded state."
        )
    return data_processor_instance

# --- API Endpoints ---
@app.get("/api/health")
async def health_check():
    """Checks the health of the server and the data processing status."""
    is_ready = data_processor_instance is not None
    return {
        'status': 'healthy' if is_ready else 'degraded',
        'data_ready': is_ready,
        'data_rows': len(data_processor_instance.df) if is_ready else 0,
    }

@app.get("/api/analytics/summary")
async def get_analytics_summary(
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None),
    channels: List[str] = Query([])
):
    """Provides a high-level summary of marketing analytics."""
    return dp.get_summary_data(dateFrom, dateTo, channels)

@app.get("/api/analytics/conversion-trend")
async def get_conversion_trend(
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None),
    channels: List[str] = Query([])
):
    """Shows the trend of conversions over a specified period."""
    return dp.get_conversion_trend(dateFrom, dateTo, channels)

@app.get("/api/analytics/spend-per-channel")
async def get_spend_per_channel(
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None)
):
    """Breaks down marketing spend by channel."""
    return dp.get_spend_per_channel(dateFrom, dateTo)

@app.get("/api/analytics/roi-by-channel")
async def get_roi_by_channel(
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None)
):
    """Calculates the Return on Investment (ROI) for each channel."""
    return dp.get_roi_by_channel(dateFrom, dateTo)

@app.get("/api/analytics/efficiency-metrics")
async def get_efficiency_metrics(
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None)
):
    """Returns key efficiency metrics like CPA, CPL, etc., by channel."""
    return dp.get_efficiency_metrics(dateFrom, dateTo)

@app.get("/api/analytics/channel-dynamics/{channel}")
async def get_channel_dynamics(
    channel: str,
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None)
):
    """Provides detailed performance metrics for a specific channel over time."""
    return dp.get_channel_dynamics(channel, dateFrom, dateTo)

@app.get("/api/analytics/adstock/{channel}")
async def get_adstock_data(channel: str, dp: DataProcessor = Depends(get_data_processor)):
    """Visualizes the adstock (decay effect) for a given channel."""
    return dp.get_adstock_data(channel)

@app.get("/api/analytics/spend-contribution")
async def get_spend_contribution(
    dp: DataProcessor = Depends(get_data_processor),
    dateFrom: Optional[str] = Query(None),
    dateTo: Optional[str] = Query(None)
):
    """Analyzes the contribution of each channel's spend to the total sales."""
    return dp.get_spend_contribution_analysis(dateFrom, dateTo)

@app.post("/api/optimization/run")
async def run_optimization(request: OptimizationRequest, dp: DataProcessor = Depends(get_data_processor)):
    """Runs a budget optimization based on the provided constraints."""
    model = MeridianModel()
    model.train(dp.df)  # This is a mock training call
    base_optimization = model.get_optimized_spend()

    total_current = sum(base_optimization.values())
    ratio = request.budget / total_current if total_current else 0
    optimized_spend = {k: v * ratio for k, v in base_optimization.items()}

    # Calculate expected metrics
    expected_conversions = request.budget * 0.02
    expected_cpa = request.budget / expected_conversions if expected_conversions > 0 else 0
    
    # Create channel comparison data for charts
    current_spend = {k: v * 0.8 for k, v in optimized_spend.items()}  # Mock current spend
    channel_comparison = []
    for channel in optimized_spend.keys():
        channel_comparison.append({
            'channel': channel,
            'current': int(current_spend[channel]),
            'optimized': int(optimized_spend[channel])
        })
    
    # Create allocation data for pie charts
    total_optimized = sum(optimized_spend.values())
    total_current = sum(current_spend.values())
    
    current_allocation = []
    optimized_allocation = []
    
    for channel, spend in optimized_spend.items():
        current_allocation.append({
            'name': channel,
            'value': (current_spend[channel] / total_current * 100) if total_current > 0 else 0,
            'rawValue': f"${int(current_spend[channel]):,}"
        })
        optimized_allocation.append({
            'name': channel,
            'value': (spend / total_optimized * 100) if total_optimized > 0 else 0,
            'rawValue': f"${int(spend):,}"
        })

    return {
        'optimizedSpend': optimized_spend,
        'performanceMetrics': {
            'expectedROI': 2.5,
            'expectedConversions': int(expected_conversions),
            'expectedImpressions': int(request.budget * 50),
            'incrementalSales': request.budget * 2.0
        },
        'metrics': {
            'expectedConversions': int(expected_conversions),
            'expectedROI': 2.5,
            'expectedCPA': round(expected_cpa, 2),
            'optimizedBudget': int(request.budget),
            'expectedRevenue': int(request.budget * 2.5),
            'budgetUtilization': 100.0
        },
        'channelComparison': channel_comparison,
        'currentAllocation': current_allocation,
        'optimizedAllocation': optimized_allocation,
        'totalBudget': request.budget,
        'timeHorizon': request.timeHorizon
    }

# --- Main Execution ---
if __name__ == '__main__':
    import uvicorn
    # Correct way to run uvicorn programmatically for development
    uvicorn.run("server:app", host="0.0.0.0", port=5001, reload=True)
