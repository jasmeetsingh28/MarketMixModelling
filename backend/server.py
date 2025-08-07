"""
Marketing Analytics Backend Server
Streamlined for performance and stability, powered by Meridian-MMM.
"""

import logging
import os
import sys
from typing import Dict, List, Optional, Any

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# --- Configuration ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Path Setup ---
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db_processor import DataProcessor
# Import MeridianModel directly from the file
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'modelling', 'models'))
from meridian_mmm import MeridianModel

# --- Pydantic Models ---
class OptimizationRequest(BaseModel):
    budget: float = 50000
    timeHorizon: int = 3
    channelConstraints: Dict[str, Any] = {}

# --- FastAPI Application ---
app = FastAPI(
    title="Marketing Analytics API",
    description="Marketing Mix Modeling powered by Meridian.",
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
meridian_model_instance: Optional[MeridianModel] = None
training_data_df: Optional[pd.DataFrame] = None

# --- Application Lifecycle Events ---
@app.on_event("startup")
def startup_event():
    """
    On startup, load data and train the Meridian model.
    """
    global meridian_model_instance, training_data_df
    logger.info("Server startup: Initializing data processor and training Meridian model...")
    try:
        # Initialize PostgreSQL data processor and load data
        dp = DataProcessor()
        training_data_df = dp._execute_query("SELECT * FROM marketing_data")
        logger.info(f"Loaded {len(training_data_df)} rows for training.")
        
        # Initialize and train Meridian model
        config = {
            "model_type": "meridian",
            "channels": list(training_data_df['platform'].unique()),
            "date_range": (str(training_data_df['week'].min()), str(training_data_df['week'].max())),
            "target_metric": "sales"
        }
        meridian_model_instance = MeridianModel(config)
        meridian_model_instance._build_model(training_data_df)
        meridian_model_instance._fit_model(training_data_df)
        logger.info("Meridian model trained successfully.")
        
    except Exception as e:
        logger.error(f"FATAL: Could not train model during startup. Error: {e}", exc_info=True)
        meridian_model_instance = None

# --- Dependency Injection ---
def get_meridian_model() -> MeridianModel:
    """
    FastAPI dependency to get the trained Meridian model instance.
    """
    if meridian_model_instance is None:
        raise HTTPException(
            status_code=503,
            detail="The Meridian model is not available. The server may be in a degraded state."
        )
    return meridian_model_instance

# --- API Endpoints ---
@app.get("/api/health")
async def health_check(model: MeridianModel = Depends(get_meridian_model)):
    """Checks the health of the server and the model."""
    return {
        'status': 'healthy' if model else 'degraded',
        'model_ready': model is not None,
    }

@app.get("/api/analytics/summary")
async def get_analytics_summary(model: MeridianModel = Depends(get_meridian_model)):
    """Provides a high-level summary of marketing analytics from the model."""
    contributions = model.get_channel_contribution(training_data_df)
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
        'totalImpressions': int(total_impressions)
    }

@app.get("/api/analytics/roi-by-channel")
async def get_roi_by_channel(model: MeridianModel = Depends(get_meridian_model)):
    """Calculates the Return on Investment (ROI) for each channel using the model."""
    contributions = model.get_channel_contribution(training_data_df)
    return [
        {
            'channel': channel,
            'roi': round(data['roi'], 2),
            'spend': round(data['spend'], 2),
            'revenue': round(data['sales'], 2)
        }
        for channel, data in contributions.items()
    ]

@app.get("/api/analytics/efficiency-metrics")
async def get_efficiency_metrics(model: MeridianModel = Depends(get_meridian_model)):
    """Returns key efficiency metrics like CPA, CPL, etc., by channel."""
    contributions = model.get_channel_contribution(training_data_df)
    
    efficiency_metrics = []
    for channel, data in contributions.items():
        spend = data['spend']
        sales = data['sales']
        clicks = data['clicks']
        impressions = data['impressions']
        
        cpc = spend / clicks if clicks > 0 else 0
        ctr = clicks / impressions if impressions > 0 else 0
        conversion_rate = sales / clicks if clicks > 0 else 0
        
        efficiency_metrics.append({
            'channel': channel,
            'cpc': round(cpc, 2),
            'ctr': round(ctr, 4),
            'conversionRate': round(conversion_rate, 4),
            'roi': round(data['roi'], 2)
        })
        
    return efficiency_metrics

@app.get("/api/analytics/conversion-trend")
async def get_conversion_trend(model: MeridianModel = Depends(get_meridian_model)):
    """Shows the trend of conversions over a specified period."""
    weekly_data = training_data_df.groupby('week').agg({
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
async def get_spend_per_channel(model: MeridianModel = Depends(get_meridian_model)):
    """Breaks down marketing spend by channel."""
    weekly_data = training_data_df.groupby(['week', 'platform']).agg({
        'cost': 'sum'
    }).reset_index()
    
    pivot_data = weekly_data.pivot(index='week', columns='platform', values='cost').fillna(0).reset_index()
    
    result = []
    for _, row in pivot_data.iterrows():
        data = {'date': row['week'].strftime('%b %d')}
        for channel in model.config['channels']:
            data[channel.lower().replace(' ', '')] = round(row.get(channel, 0), 2)
        result.append(data)
        
    return result

@app.get("/api/analytics/adstock/{channel}")
async def get_adstock_data(channel: str, model: MeridianModel = Depends(get_meridian_model)):
    """Visualizes the adstock (decay effect) for a given channel."""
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
    
    if mapped_channel not in model.adstock_params:
        raise HTTPException(status_code=404, detail=f"Adstock data not found for channel: {channel}")
    
    params = model.adstock_params[mapped_channel]
    decay_rate = params['decay_rate']
    
    curve_data = [{'day': i, 'effect': round(pow(decay_rate, i), 4)} for i in range(30)]
    
    return {
        'curve': curve_data,
        'parameters': {
            'decayRate': round(decay_rate, 2),
            'halfLife': int(-2.3 / decay_rate) if decay_rate > 0 else 0
        }
    }

@app.get("/api/analytics/channel-dynamics/{channel}")
async def get_channel_dynamics(channel: str, model: MeridianModel = Depends(get_meridian_model)):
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
    
    response_curve = model.get_response_curve(mapped_channel)
    if not response_curve:
        raise HTTPException(status_code=404, detail=f"No response curve data for channel: {channel}")
    return response_curve

@app.get("/api/analytics/spend-contribution")
async def get_spend_contribution(model: MeridianModel = Depends(get_meridian_model)):
    """Analyzes the contribution of each channel's spend to the total sales."""
    contributions = model.get_channel_contribution(training_data_df)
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
async def run_optimization(request: OptimizationRequest, model: MeridianModel = Depends(get_meridian_model)):
    """Runs a budget optimization using the trained Meridian model."""
    logger.info(f"Running optimization with budget: ${request.budget}")
    
    # Get optimized spend from the model
    optimized_spend_raw = model.get_optimized_spend()
    
    # Scale to the requested budget
    total_optimized_raw = sum(optimized_spend_raw.values())
    scaling_factor = request.budget / total_optimized_raw if total_optimized_raw > 0 else 1
    
    optimized_spend = {channel: spend * scaling_factor for channel, spend in optimized_spend_raw.items()}
    
    # Get current and expected performance from the model
    channel_contributions = model.get_channel_contribution(training_data_df)
    
    # Calculate current spend for comparison
    total_current_spend = sum(c['spend'] for c in channel_contributions.values())
    current_spend = {
        channel: (data['spend'] / total_current_spend) * request.budget if total_current_spend > 0 else 0
        for channel, data in channel_contributions.items()
    }

    # Calculate expected performance metrics
    expected_revenue = sum(optimized_spend[c] * channel_contributions[c].get('roi', 0) for c in optimized_spend)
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
            'incrementalSales': int(expected_revenue - sum(c['spend'] * c.get('roi', 0) for c in channel_contributions.values()))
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
    uvicorn.run("server:app", host="0.0.0.0", port=5001, reload=True)
