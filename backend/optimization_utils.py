"""
Optimization Utilities for Marketing Analytics
Handles budget optimization calculations and performance metrics
"""

import pandas as pd
from typing import Dict, Any

def optimize_with_constraints(base_spend: Dict[str, float], total_budget: float, 
                            constraints: Dict[str, Dict[str, float]]) -> Dict[str, float]:
    """Apply budget constraints to optimization results"""
    # Map platform names to constraint keys
    platform_mapping = {
        'Facebook': 'facebook',
        'Google Search': 'google',
        'Instagram': 'instagram',
        'LinkedIn': 'linkedin',
        'Twitter': 'twitter'
    }
    
    # Initialize with base spend
    optimized = {}
    total_allocated = 0
    
    for platform, spend in base_spend.items():
        constraint_key = platform_mapping.get(platform, platform.lower())
        if constraint_key in constraints:
            min_spend = constraints[constraint_key].get('min', 0)
            max_spend = constraints[constraint_key].get('max', spend)
            weight = constraints[constraint_key].get('weight', 1)
            
            # Apply constraints
            allocated = max(min_spend, min(max_spend, spend * weight))
            optimized[platform] = allocated
            total_allocated += allocated
        else:
            # If no constraints, use proportional allocation
            optimized[platform] = spend
            total_allocated += spend
    
    # Scale to budget if needed
    if total_allocated > 0 and total_allocated != total_budget:
        scale_factor = total_budget / total_allocated
        for platform in optimized:
            optimized[platform] *= scale_factor
    
    return optimized

def calculate_performance_metrics(optimized_spend: Dict[str, float], 
                                data: pd.DataFrame) -> Dict[str, Any]:
    """Calculate expected performance metrics from optimized spend"""
    total_spend = sum(optimized_spend.values())
    
    # Get historical performance by channel
    historical_metrics = data.groupby('platform').agg({
        'roi': 'mean',
        'conversion_rate': 'mean',
        'ctr': 'mean'
    }).to_dict('index')
    
    expected_revenue = 0
    expected_conversions = 0
    
    for platform, spend in optimized_spend.items():
        if platform in historical_metrics:
            roi = historical_metrics[platform]['roi']
            conv_rate = historical_metrics[platform]['conversion_rate']
            
            platform_revenue = spend * roi
            platform_conversions = spend * conv_rate * 10  # Rough conversion calculation
            
            expected_revenue += platform_revenue
            expected_conversions += platform_conversions
    
    return {
        'expectedRevenue': expected_revenue,
        'expectedROI': expected_revenue / total_spend if total_spend > 0 else 0,
        'expectedConversions': int(expected_conversions),
        'budgetUtilization': 100.0  # Assuming full budget utilization
    }