# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from datetime import datetime
import os

class MeridianModel:
    """
    Simplified Meridian-like MMM model for marketing analytics.
    Implements response curves, adstock effects, and budget optimization.
    """
    
    def __init__(self, config):
        self.config = config
        self.channel_performance = {}
        self.adstock_params = {}
        self.response_curves = {}
        self.model = None
        
    def _build_model(self, data: pd.DataFrame):
        """
        Build the Meridian model structure with real data analysis.
        """
        print(f"Building Meridian model structure with config: {self.config}")
        
        # Analyze channel performance
        self.channel_performance = data.groupby('platform').agg({
            'cost': 'sum',
            'sales': 'sum',
            'impressions': 'sum',
            'clicks': 'sum'
        }).to_dict('index')
        
        # Calculate ROI and efficiency metrics for each channel
        for channel in self.channel_performance:
            metrics = self.channel_performance[channel]
            metrics['roi'] = metrics['sales'] / metrics['cost'] if metrics['cost'] > 0 else 0
            metrics['ctr'] = metrics['clicks'] / metrics['impressions'] if metrics['impressions'] > 0 else 0
            metrics['conversion_rate'] = metrics['sales'] / metrics['clicks'] if metrics['clicks'] > 0 else 0
        
        print("Model structure built with real performance data.")

    def _fit_model(self, data: pd.DataFrame):
        """
        Fit the Meridian model with historical data.
        """
        print("Fitting Meridian model with historical data...")
        
        # Simulate adstock parameters for each channel
        channels = data['platform'].unique()
        for channel in channels:
            channel_data = data[data['platform'] == channel]
            
            # Calculate basic adstock parameters (simplified)
            self.adstock_params[channel] = {
                'decay_rate': np.random.uniform(0.3, 0.8),  # Decay rate
                'saturation_point': channel_data['cost'].quantile(0.8),  # Saturation point
                'efficiency': channel_data['sales'].sum() / channel_data['cost'].sum() if channel_data['cost'].sum() > 0 else 1
            }
            
            # Generate response curve for this channel
            self._generate_response_curve(channel, channel_data)
        
        self.model = {
            'fitted': True,
            'channels': channels,
            'data_period': (data['week'].min(), data['week'].max()),
            'total_observations': len(data)
        }
        print("Meridian model fitting complete.")
        
    def _generate_response_curve(self, channel: str, channel_data: pd.DataFrame):
        """
        Generate response curve for a channel based on historical data.
        """
        # Calculate base metrics
        total_cost = channel_data['cost'].sum()
        total_sales = channel_data['sales'].sum()
        avg_roi = total_sales / total_cost if total_cost > 0 else 2.4
        
        # Estimate saturation point from historical data
        saturation_point = channel_data['cost'].quantile(0.8)
        
        # Generate response curve points
        min_spend = channel_data['cost'].min() * 0.1
        max_spend = saturation_point * 2.0
        spend_points = np.linspace(min_spend, max_spend, 50)
        
        response_curve = []
        for spend in spend_points:
            # Apply diminishing returns model (similar to Meridian)
            saturation_factor = 1 / (1 + (spend / saturation_point) ** 0.5)  # Diminishing returns
            
            # Calculate expected performance at this spend level
            expected_sales = spend * avg_roi * saturation_factor
            expected_conversions = spend * (total_sales / channel_data['clicks'].sum()) * saturation_factor if channel_data['clicks'].sum() > 0 else 0
            
            # Calculate efficiency metrics at this spend level
            roi_at_spend = avg_roi * saturation_factor
            cpa_at_spend = spend / expected_sales if expected_sales > 0 else 0
            
            response_curve.append({
                'spend': round(float(spend), 2),
                'revenue': round(float(expected_sales), 2),
                'conversions': round(float(expected_conversions), 0),
                'roi': round(float(roi_at_spend), 2),
                'cpa': round(float(cpa_at_spend), 2),
                'efficiency': round(float(saturation_factor), 3)
            })
        
        self.response_curves[channel] = response_curve

    def predict(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions with the fitted Meridian model.
        """
        if not self.model:
            raise RuntimeError("Model is not trained. Call train() first.")

        print("Making predictions with Meridian model.")
        
        predictions = []
        for _, row in data.iterrows():
            platform = row['platform']
            cost = row['cost']
            
            if platform in self.adstock_params:
                params = self.adstock_params[platform]
                # Apply adstock transformation and saturation
                adstock_cost = cost * (1 - params['decay_rate'])
                saturated_cost = adstock_cost / (1 + adstock_cost / params['saturation_point'])
                predicted_sales = saturated_cost * params['efficiency']
            else:
                predicted_sales = cost * 1.2  # Default prediction
            
            predictions.append({
                'week': row['week'],
                'platform': platform,
                'predicted_sales': predicted_sales,
                'actual_sales': row.get('sales', 0)
            })
        
        return pd.DataFrame(predictions)

    def get_optimized_spend(self) -> dict:
        """
        Get optimized marketing spend based on channel efficiency and saturation.
        """
        if not self.model:
            raise RuntimeError("Model is not trained. Call train() first.")

        print("Calculating optimized spend based on channel performance.")
        
        optimized_spend = {}
        
        # Calculate optimal allocation based on efficiency and saturation
        for channel, params in self.adstock_params.items():
            efficiency = params['efficiency']
            saturation_point = params['saturation_point']
            
            # Optimal spend is typically around 70-80% of saturation point
            optimal_spend = saturation_point * 0.75
            optimized_spend[channel] = optimal_spend
        
        return optimized_spend

    def get_channel_contribution(self, data: pd.DataFrame) -> dict:
        """
        Calculate the contribution of each channel to total sales.
        """
        if not self.model:
            raise RuntimeError("Model is not trained. Call train() first.")
        
        channel_contributions = {}
        total_sales = data['sales'].sum()
        
        for channel in data['platform'].unique():
            channel_data = data[data['platform'] == channel]
            channel_sales = channel_data['sales'].sum()
            contribution = (channel_sales / total_sales * 100) if total_sales > 0 else 0
            
            channel_contributions[channel] = {
                'sales': channel_sales,
                'contribution_percent': contribution,
                'spend': channel_data['cost'].sum(),
                'roi': channel_sales / channel_data['cost'].sum() if channel_data['cost'].sum() > 0 else 0,
                'clicks': channel_data['clicks'].sum(),
                'impressions': channel_data['impressions'].sum()
            }
        
        return channel_contributions
        
    def get_response_curve(self, channel: str) -> list:
        """
        Get the response curve for a specific channel.
        """
        if channel in self.response_curves:
            return self.response_curves[channel]
        return [] 