import pandas as pd
import numpy as np
from .bayesian_mmm import BayesianMMM
from config.schemas import MeridianConfig

class MeridianModel(BayesianMMM):
    """
    Enhanced Meridian-like MMM model with real data processing capabilities.
    """
    def __init__(self, config: MeridianConfig):
        super().__init__(config)
        self.channel_performance = {}
        self.adstock_params = {}

    def _build_model(self, data: pd.DataFrame):
        """
        Build the Meridian model structure with real data analysis.
        """
        print(f"Building Meridian model structure with config: {self.config.dict()}")
        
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
        
        self.model = {
            'fitted': True,
            'channels': channels,
            'data_period': (data['week'].min(), data['week'].max()),
            'total_observations': len(data)
        }
        print("Meridian model fitting complete.")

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
                'roi': channel_sales / channel_data['cost'].sum() if channel_data['cost'].sum() > 0 else 0
            }
        
        return channel_contributions 