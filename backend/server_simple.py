"""
Marketing Analytics Backend Server - Simplified Version
Mock implementation for development without Meridian dependencies.
"""

import logging
import os
import sys
from typing import Dict, List, Optional, Any
import random
from datetime import datetime, timedelta

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Path Setup ---
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db_processor import DataProcessor

# --- Pydantic Models ---
class OptimizationRequest(BaseModel):
    budget: float = 50000
    timeHorizon: int = 3
    channelConstraints: Dict[str, Any] = {}

# --- FastAPI Application ---
app = FastAPI(
    title="Marketing Analytics API",
    description="Marketing Mix Modeling - Development Version",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Globals & State Management ---
training_data_df: Optional[pd.DataFrame] = None
channels: List[str] = []

# --- Application Lifecycle Events ---
@app.on_event("startup")
def startup_event():
    """Initialize data processor and load training data."""
    global training_data_df, channels
    logger.info("Server startup: Loading data...")
    try:
        dp = DataProcessor()
        training_data_df = dp.get_marketing_data()
        channels = list(training_data_df['platform'].unique()) if training_data_df is not None else []
        logger.info(f"Loaded {len(training_data_df)} rows for {len(channels)} channels: {channels}")
    except Exception as e:
        logger.error(f"FATAL: Could not load data during startup. Error: {e}", exc_info=True)
        training_data_df = None

# --- Helper Functions ---
def get_channel_contributions(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Calculate channel contributions from raw data."""
    if df is None or df.empty:
        return {}
    
    # Group by platform and calculate totals
    platform_stats = df.groupby('platform').agg({
        'cost': 'sum',
        'sales': 'sum',
        'clicks': 'sum',
        'impressions': 'sum'
    }).reset_index()
    
    # Calculate derived metrics
    total_sales = platform_stats['sales'].sum()
    contributions = {}
    
    for _, row in platform_stats.iterrows():
        platform = row['platform']
        spend = float(row['cost'])
        sales = float(row['sales'])
        clicks = float(row['clicks'])
        impressions = float(row['impressions'])
        
        roi = sales / spend if spend > 0 else 0
        contribution_percent = (sales / total_sales * 100) if total_sales > 0 else 0
        
        contributions[platform] = {
            'spend': round(spend, 2),
            'sales': round(sales, 2),
            'clicks': round(clicks, 2),
            'impressions': round(impressions, 2),
            'roi': round(roi, 2),
            'contribution_percent': round(contribution_percent, 2)
        }
    
    return contributions

def get_efficiency_metrics_mock(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Calculate efficiency metrics per channel from data."""
    if df is None or df.empty:
        return []
    
    contributions = get_channel_contributions(df)
    
    efficiency_metrics = []
    for channel, data in contributions.items():
        spend = data['spend']
        sales = data['sales']
        clicks = data['clicks']
        
        # Calculate efficiency metrics for this channel
        roas = sales / spend if spend > 0 else 0
        cpa = spend / clicks if clicks > 0 else 0
        cpl = spend / clicks if clicks > 0 else 0  # Same as CPA for now
        cpc = spend / clicks if clicks > 0 else 0
        
        efficiency_metrics.append({
            'channel': channel,
            'roas': round(roas, 2),
            'roas_change': round(random.uniform(-5, 15), 1),  # Mock change
            'cpa': round(cpa, 2),
            'cpa_change': round(random.uniform(-10, 5), 1),
            'cpl': round(cpl, 2),
            'cpl_change': round(random.uniform(-8, 12), 1),
            'cpc': round(cpc, 2),
            'cpc_change': round(random.uniform(-15, 8), 1)
        })
    
    return efficiency_metrics

# --- Dependency Injection ---
def get_training_data() -> pd.DataFrame:
    """FastAPI dependency to get the loaded training data DataFrame."""
    if training_data_df is None or training_data_df.empty:
        raise HTTPException(
            status_code=503,
            detail="Training data is not available. The server may be in a degraded state."
        )
    return training_data_df

# --- API Endpoints ---
@app.get("/api/health")
async def health_check():
    """Checks the health of the server."""
    return {
        'status': 'healthy' if training_data_df is not None else 'degraded',
        'data_ready': training_data_df is not None,
        'channels': channels
    }

@app.get("/api/analytics/summary")
async def get_analytics_summary(df: pd.DataFrame = Depends(get_training_data)):
    """Provides a high-level summary of marketing analytics."""
    contributions = get_channel_contributions(df)
    total_spend = sum(c['spend'] for c in contributions.values())
    total_sales = sum(c['sales'] for c in contributions.values())
    total_conversions = sum(c['clicks'] for c in contributions.values())
    total_impressions = sum(c['impressions'] for c in contributions.values())
    avg_roi = total_sales / total_spend if total_spend > 0 else 0
    
    return {
        'totalSpend': round(total_spend, 2),
        'totalSales': round(total_sales, 2),
        'averageROI': round(avg_roi, 2),
        'totalConversions': int(total_conversions),
        'totalImpressions': int(total_impressions),
        # Add change indicators (mock values for now)
        'spendChange': round(random.uniform(-10, 20), 1),
        'impressionsChange': round(random.uniform(-5, 25), 1), 
        'conversionsChange': round(random.uniform(-8, 18), 1),
        'roiChange': round(random.uniform(-15, 30), 1)
    }

@app.get("/api/analytics/roi-by-channel")
async def get_roi_by_channel(df: pd.DataFrame = Depends(get_training_data)):
    """Calculates the Return on Investment (ROI) for each channel."""
    contributions = get_channel_contributions(df)
    return [
        {
            'channel': channel,
            'roi': data['roi'],
            'spend': data['spend'],
            'revenue': data['sales']
        }
        for channel, data in contributions.items()
    ]

@app.get("/api/analytics/efficiency-metrics")
async def get_efficiency_metrics(df: pd.DataFrame = Depends(get_training_data)):
    """Returns key efficiency metrics."""
    return get_efficiency_metrics_mock(df)

@app.get("/api/analytics/conversion-trend")
async def get_conversion_trend(df: pd.DataFrame = Depends(get_training_data)):
    """Shows the trend of conversions over a specified period."""
    weekly_data = df.groupby('week').agg({
        'clicks': 'sum',
        'sales': 'sum'
    }).reset_index()
    
    weekly_data['conversion_rate'] = weekly_data['sales'] / weekly_data['clicks'].replace(0, 1)
    
    return [
        {
            'date': row['week'].strftime('%Y-%m-%d'),
            'conversions': int(row['clicks']),
            'conversionRate': round(float(row['conversion_rate']), 2),
            'revenue': round(float(row['sales']), 2)
        }
        for _, row in weekly_data.iterrows()
    ]

@app.get("/api/analytics/spend-per-channel")
async def get_spend_per_channel(df: pd.DataFrame = Depends(get_training_data)):
    """Breaks down marketing spend by channel."""
    weekly_data = df.groupby(['week', 'platform']).agg({
        'cost': 'sum'
    }).reset_index()
    
    pivot_data = weekly_data.pivot(index='week', columns='platform', values='cost').fillna(0).reset_index()
    
    result = []
    for _, row in pivot_data.iterrows():
        data = {'date': row['week'].strftime('%b %d')}
        for channel in channels:
            data[channel.lower().replace(' ', '')] = round(row.get(channel, 0), 2)
        result.append(data)
        
    return result

@app.get("/api/analytics/channel-dynamics/{channel}")
async def get_channel_dynamics(channel: str, df: pd.DataFrame = Depends(get_training_data)):
    """Provides detailed performance metrics for a specific channel over time."""
    channel_mapping = {
        'facebook': 'Facebook',
        'google': 'Google Search',
        'instagram': 'Instagram',
        'youtube': 'YouTube',
        'tv': 'TV',
        'ooh': 'OOH',
        'papermedia': 'Paper Media'
    }
    mapped_channel = channel_mapping.get(channel.lower(), channel)
    
    # Get channel data from contributions
    contributions = get_channel_contributions(df)
    if mapped_channel not in contributions:
        raise HTTPException(status_code=404, detail=f"Channel {channel} not found. Available channels: {list(contributions.keys())}")
    
    channel_data = contributions[mapped_channel]
    
    # Generate a simple response curve using basic calculations
    current_spend = float(channel_data['spend'])
    current_roi = float(channel_data['roi'])
    
    # Create a simple response curve with 20 points
    curve_data = []
    for i in range(21):
        spend_multiplier = i * 0.1  # 0x to 2x current spend
        spend = current_spend * spend_multiplier
        
        # Simple diminishing returns curve
        if spend_multiplier == 0:
            revenue = 0
            roi = 0
            conversions = 0
        else:
            # Diminishing returns: ROI decreases as spend increases
            efficiency = 1.0 / (1.0 + spend_multiplier * 0.5)  # Simple saturation curve
            roi = current_roi * efficiency
            revenue = spend * roi
            conversions = revenue * 0.01  # Assume 1% conversion value
        
        curve_data.append({
            "spend": round(spend, 2),
            "revenue": round(revenue, 2),
            "conversions": round(conversions, 2),
            "roi": round(roi, 2),
            "cpa": round(spend / conversions, 2) if conversions > 0 else 0.0,
            "efficiency": round(efficiency, 3) if spend_multiplier > 0 else 1.0
        })
    
    return curve_data

@app.get("/api/analytics/adstock/{channel}")
async def get_adstock_data(channel: str, df: pd.DataFrame = Depends(get_training_data)):
    """Return mock adstock curve data for a channel."""
    # Simple mock adstock curve data
    adstock_data = []
    for i in range(20):
        week = i + 1
        # Mock adstock decay effect (exponential decay)
        effect = 1.0 * (0.8 ** i)  # 80% retention rate
        adstock_data.append({
            "week": week,
            "effect": round(effect, 3),
            "carryover": round(effect * 0.5, 3)  # 50% carryover
        })
    
    return {
        "channel": channel,
        "adstock_curve": adstock_data,
        "half_life": 3.5,  # Mock half-life in weeks
        "peak_effect_week": 1
    }

@app.get("/api/analytics/spend-contribution")
async def get_spend_contribution(df: pd.DataFrame = Depends(get_training_data)):
    """Analyzes the contribution of each channel's spend to the total sales."""
    contributions = get_channel_contributions(df)
    total_sales = sum(c['sales'] for c in contributions.values())
    total_spend = sum(c['spend'] for c in contributions.values())
    
    return [
        {
            'channel': channel,
            'spend': data['spend'],
            'revenue': data['sales'],
            'contribution_percent': data['contribution_percent'],
            'spendShare': (data['spend'] / total_spend * 100) if total_spend > 0 else 0,
            'conversionShare': (data['sales'] / total_sales * 100) if total_sales > 0 else 0,
        }
        for channel, data in contributions.items()
    ]

@app.post("/api/optimization/run")
async def run_optimization(request: OptimizationRequest, df: pd.DataFrame = Depends(get_training_data)):
    """Runs a budget optimization using simple ROI-based allocation."""
    logger.info(f"Running optimization with budget: ${request.budget}")
    
    # Get channel contributions
    channel_contributions = get_channel_contributions(df)
    
    if not channel_contributions:
        return {"error": "No channel data available"}
    
    # Calculate ROI-weighted allocation
    total_roi = sum(data['roi'] for data in channel_contributions.values())
    
    if total_roi > 0:
        # Weight allocation by ROI
        optimized_spend = {}
        for channel, data in channel_contributions.items():
            weight = data['roi'] / total_roi
            optimized_spend[channel] = request.budget * weight
    else:
        # Equal allocation fallback
        equal_allocation = request.budget / len(channel_contributions)
        optimized_spend = {
            channel: equal_allocation 
            for channel in channel_contributions.keys()
        }
    
    # Calculate current spend for comparison
    total_current_spend = sum(c['spend'] for c in channel_contributions.values())
    current_spend = {
        channel: (data['spend'] / total_current_spend) * request.budget if total_current_spend > 0 else 0
        for channel, data in channel_contributions.items()
    }

    # Calculate expected performance metrics
    expected_revenue = sum(optimized_spend[c] * channel_contributions[c]['roi'] for c in optimized_spend)
    expected_roi = expected_revenue / request.budget if request.budget > 0 else 0
    expected_conversions = sum(optimized_spend[c] * (channel_contributions[c]['sales'] / channel_contributions[c]['spend'] if channel_contributions[c]['spend'] > 0 else 0) for c in optimized_spend)

    channel_comparison = [
        {'channel': c, 'current': int(current_spend.get(c, 0)), 'optimized': int(optimized_spend.get(c, 0))}
        for c in optimized_spend.keys()
    ]

    current_allocation = [
        {'name': c, 'value': (current_spend.get(c, 0) / request.budget * 100) if request.budget > 0 else 0, 'rawValue': f"${int(current_spend.get(c, 0)):,}"}
        for c in current_spend
    ]
    
    optimized_allocation = [
        {'name': c, 'value': (optimized_spend.get(c, 0) / request.budget * 100) if request.budget > 0 else 0, 'rawValue': f"${int(optimized_spend.get(c, 0)):,}"}
        for c in optimized_spend
    ]
    
    return {
        'optimizedSpend': optimized_spend,
        'performanceMetrics': {
            'expectedROI': round(expected_roi, 2),
            'expectedRevenue': int(expected_revenue),
            'incrementalSales': int(expected_revenue - sum(c['spend'] * c['roi'] for c in channel_contributions.values()))
        },
        'metrics': {
            'expectedConversions': int(expected_conversions),
            'expectedROI': round(expected_roi, 2),
            'expectedCPA': round(request.budget / expected_conversions if expected_conversions > 0 else 0, 2),
            'optimizedBudget': int(request.budget),
            'expectedRevenue': int(expected_revenue),
            'budgetUtilization': 100.0
        },
        'channelComparison': channel_comparison,
        'currentAllocation': current_allocation,
        'optimizedAllocation': optimized_allocation,
        'totalBudget': request.budget,
        'timeHorizon': request.timeHorizon,
    }

# --- Main Execution ---
if __name__ == '__main__':
    import uvicorn
    uvicorn.run("server_simple:app", host="0.0.0.0", port=5001, reload=True)
