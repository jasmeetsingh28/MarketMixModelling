"""
Data Processing Module for Marketing Analytics
Handles SRD data processing and analytics calculations
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

class DataProcessor:
    """Handles SRD data processing and analytics calculations"""
    
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load and preprocess SRD data"""
        try:
            self.df = pd.read_csv(self.data_path)
            # Convert week to datetime
            self.df['week'] = pd.to_datetime(self.df['week'], format='%d-%m-%Y')
            # Create derived metrics
            self.df['cpc'] = self.df['cost'] / self.df['clicks'].replace(0, 1)
            self.df['ctr'] = self.df['clicks'] / self.df['impressions'].replace(0, 1)
            self.df['conversion_rate'] = self.df['sales'] / self.df['clicks'].replace(0, 1)
            self.df['roi'] = self.df['sales'] / self.df['cost'].replace(0, 1)
            print(f"Data loaded successfully: {len(self.df)} rows")
        except Exception as e:
            print(f"Error loading data: {e}")
            # Create dummy data if file doesn't exist
            self.create_dummy_data()
    
    def create_dummy_data(self):
        """Create dummy data for development"""
        dates = pd.date_range(start='2022-01-01', end='2023-12-31', freq='W')
        channels = ['Facebook', 'Google Search', 'Instagram', 'LinkedIn', 'Twitter']
        countries = ['India', 'UAE', 'Saudi Arabia', 'Qatar', 'France', 'Italy', 'Spain']
        
        data = []
        for date in dates:
            for channel in channels:
                for country in countries:
                    cost = np.random.uniform(500, 5000)
                    impressions = np.random.uniform(10000, 100000)
                    clicks = impressions * np.random.uniform(0.01, 0.05)
                    sales = cost * np.random.uniform(0.5, 3.0)
                    
                    data.append({
                        'week': date,
                        'channel': 'Digital',
                        'platform': channel,
                        'country': country,
                        'cost': cost,
                        'impressions': impressions,
                        'clicks': clicks,
                        'sales': sales,
                        'is_promotional': np.random.choice([True, False]),
                        'promotion_type': 'Regular',
                        'is_adv': 1,
                        'cpc': cost / clicks,
                        'ctr': clicks / impressions,
                        'conversion_rate': sales / clicks,
                        'roi': sales / cost
                    })
        
        self.df = pd.DataFrame(data)
        print("Using dummy data for development")
    
    def get_summary_data(self, date_from: Optional[str] = None, date_to: Optional[str] = None, 
                        channels: Optional[List[str]] = None) -> Dict[str, Any]:
        """Get summary analytics data"""
        df_filtered = self.filter_data(date_from, date_to, channels)
        
        total_spend = df_filtered['cost'].sum()
        total_impressions = df_filtered['impressions'].sum()
        total_clicks = df_filtered['clicks'].sum()
        total_sales = df_filtered['sales'].sum()
        avg_roi = total_sales / total_spend if total_spend > 0 else 0
        
        # Calculate period changes (comparing with previous period)
        current_period = len(df_filtered['week'].unique())
        df_previous = self.get_previous_period_data(df_filtered, current_period)
        
        prev_spend = df_previous['cost'].sum() if not df_previous.empty else total_spend
        prev_impressions = df_previous['impressions'].sum() if not df_previous.empty else total_impressions
        prev_sales = df_previous['sales'].sum() if not df_previous.empty else total_sales
        prev_roi = prev_sales / prev_spend if prev_spend > 0 else avg_roi
        
        return {
            'totalSpend': float(total_spend),
            'totalImpressions': float(total_impressions),
            'totalConversions': int(total_clicks),  # Using clicks as conversions proxy
            'averageROI': float(avg_roi),
            'spendChange': float(((total_spend - prev_spend) / prev_spend * 100) if prev_spend > 0 else 0),
            'impressionsChange': float(((total_impressions - prev_impressions) / prev_impressions * 100) if prev_impressions > 0 else 0),
            'conversionsChange': float(((total_clicks - df_previous['clicks'].sum()) / df_previous['clicks'].sum() * 100) if not df_previous.empty and df_previous['clicks'].sum() > 0 else 0),
            'roiChange': float(((avg_roi - prev_roi) / prev_roi * 100) if prev_roi > 0 else 0)
        }
    
    def get_conversion_trend(self, date_from: Optional[str] = None, date_to: Optional[str] = None,
                           channels: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Get conversion trend data over time"""
        df_filtered = self.filter_data(date_from, date_to, channels)
        
        weekly_data = df_filtered.groupby('week').agg({
            'clicks': 'sum',
            'sales': 'sum',
            'cost': 'sum'
        }).reset_index()
        
        weekly_data['conversion_rate'] = weekly_data['sales'] / weekly_data['clicks'].replace(0, 1)
        weekly_data['week_str'] = weekly_data['week'].dt.strftime('%Y-%m-%d')
        
        return [
            {
                'date': row['week_str'],
                'conversions': int(row['clicks']),
                'conversionRate': float(row['conversion_rate']),
                'revenue': float(row['sales'])
            }
            for _, row in weekly_data.iterrows()
        ]
    
    def get_spend_per_channel(self, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get spend distribution by channel"""
        df_filtered = self.filter_data(date_from, date_to, None)
        
        channel_data = df_filtered.groupby('platform').agg({
            'cost': 'sum',
            'sales': 'sum',
            'impressions': 'sum',
            'clicks': 'sum'
        }).reset_index()
        
        total_spend = channel_data['cost'].sum()
        
        return [
            {
                'channel': row['platform'],
                'spend': float(row['cost']),
                'percentage': float((row['cost'] / total_spend * 100) if total_spend > 0 else 0),
                'revenue': float(row['sales']),
                'impressions': int(row['impressions']),
                'clicks': int(row['clicks'])
            }
            for _, row in channel_data.iterrows()
        ]
    
    def get_roi_by_channel(self, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get ROI by channel"""
        df_filtered = self.filter_data(date_from, date_to, None)
        
        channel_roi = df_filtered.groupby('platform').agg({
            'cost': 'sum',
            'sales': 'sum'
        }).reset_index()
        
        channel_roi['roi'] = channel_roi['sales'] / channel_roi['cost']
        
        return [
            {
                'channel': row['platform'],
                'roi': float(row['roi']),
                'spend': float(row['cost']),
                'revenue': float(row['sales'])
            }
            for _, row in channel_roi.iterrows()
        ]
    
    def get_efficiency_metrics(self, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get efficiency metrics by channel"""
        df_filtered = self.filter_data(date_from, date_to, None)
        
        efficiency_data = df_filtered.groupby('platform').agg({
            'cost': 'sum',
            'sales': 'sum',
            'clicks': 'sum',
            'impressions': 'sum',
            'cpc': 'mean',
            'ctr': 'mean',
            'conversion_rate': 'mean',
            'roi': 'mean'
        }).reset_index()
        
        # Calculate additional metrics
        efficiency_data['roas'] = efficiency_data['sales'] / efficiency_data['cost']  # Return on Ad Spend
        efficiency_data['cpa'] = efficiency_data['cost'] / efficiency_data['sales'] * 100  # Cost per 100 sales
        efficiency_data['cpl'] = efficiency_data['cost'] / efficiency_data['clicks'] * 10  # Cost per 10 clicks (leads)
        
        return [
            {
                'channel': row['platform'],
                'roas': float(row['roas']) if row['cost'] > 0 else 0,
                'cpa': float(row['cpa']) if row['sales'] > 0 else 0,
                'cpl': float(row['cpl']) if row['clicks'] > 0 else 0,
                'cpc': float(row['cpc']),
                'ctr': float(row['ctr']),
                'conversionRate': float(row['conversion_rate']),
                'roi': float(row['roi'])
            }
            for _, row in efficiency_data.iterrows()
        ]
    
    def filter_data(self, date_from: Optional[str], date_to: Optional[str], 
                   channels: Optional[List[str]]) -> pd.DataFrame:
        """Filter data by date range and channels"""
        df_filtered = self.df.copy()
        
        if date_from:
            df_filtered = df_filtered[df_filtered['week'] >= pd.to_datetime(date_from)]
        if date_to:
            df_filtered = df_filtered[df_filtered['week'] <= pd.to_datetime(date_to)]
        if channels and 'all' not in channels:
            df_filtered = df_filtered[df_filtered['platform'].isin(channels)]
        
        return df_filtered
    
    def get_previous_period_data(self, current_df: pd.DataFrame, period_weeks: int) -> pd.DataFrame:
        """Get data from previous period for comparison"""
        if current_df.empty:
            return pd.DataFrame()
        
        min_date = current_df['week'].min()
        prev_start = min_date - timedelta(weeks=period_weeks)
        prev_end = min_date - timedelta(days=1)
        
        return self.df[
            (self.df['week'] >= prev_start) & 
            (self.df['week'] <= prev_end)
        ]
    
    def get_channel_dynamics(self, channel: str, date_from: Optional[str] = None, 
                           date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get channel dynamics data for specific channel over time"""
        df_filtered = self.filter_data(date_from, date_to, None)
        
        # Map frontend channel names to platform names
        channel_mapping = {
            'facebook': 'Facebook',
            'google': 'Google Search', 
            'instagram': 'Instagram',
            'linkedin': 'LinkedIn',
            'twitter': 'Twitter'
        }
        
        platform_name = channel_mapping.get(channel.lower(), 'Facebook')
        channel_data = df_filtered[df_filtered['platform'] == platform_name]
        
        if channel_data.empty:
            return []
        
        # Aggregate by week
        weekly_data = channel_data.groupby('week').agg({
            'cost': 'sum',
            'impressions': 'sum', 
            'clicks': 'sum',
            'sales': 'sum'
        }).reset_index()
        
        # Calculate metrics
        weekly_data['cpa'] = weekly_data['cost'] / weekly_data['sales'].replace(0, 1) * 100  # Cost per 100 sales
        weekly_data['cpl'] = weekly_data['cost'] / weekly_data['clicks'].replace(0, 1) * 10   # Cost per 10 clicks
        weekly_data['cpc'] = weekly_data['cost'] / weekly_data['clicks'].replace(0, 1)
        weekly_data['ctr'] = weekly_data['clicks'] / weekly_data['impressions'].replace(0, 1)
        weekly_data['week_str'] = weekly_data['week'].dt.strftime('%Y-%m-%d')
        
        return [
            {
                'date': row['week_str'],
                'spend': float(row['cost']),
                'impressions': int(row['impressions']),
                'clicks': int(row['clicks']),
                'conversions': int(row['sales']),
                'cpa': float(row['cpa']),
                'cpl': float(row['cpl']),
                'cpc': float(row['cpc']),
                'ctr': float(row['ctr'])
            }
            for _, row in weekly_data.iterrows()
        ]
    
    def get_adstock_data(self, channel: str) -> Dict[str, Any]:
        """Get adstock curve and parameters for specific channel"""
        # Map frontend channel names to platform names
        channel_mapping = {
            'facebook': 'Facebook',
            'google': 'Google Search',
            'instagram': 'Instagram', 
            'linkedin': 'LinkedIn',
            'twitter': 'Twitter'
        }
        
        platform_name = channel_mapping.get(channel.lower(), 'Facebook')
        channel_data = self.df[self.df['platform'] == platform_name]
        
        if channel_data.empty:
            # Return default adstock parameters
            curve_data = [{'x': i, 'y': max(0, 1 - np.exp(-i * 0.05)) * np.exp(-i * 0.01)} for i in range(100)]
            return {
                'curve': curve_data,
                'parameters': {
                    'decay': 0.7,
                    'saturation': 0.8,
                    'efficiency': 2.4
                }
            }
        
        # Calculate channel-specific parameters based on actual data
        total_spend = channel_data['cost'].sum()
        total_sales = channel_data['sales'].sum()
        efficiency = total_sales / total_spend if total_spend > 0 else 2.4
        
        # Calculate decay and saturation from data patterns
        weekly_spend = channel_data.groupby('week')['cost'].sum().values
        
        # Estimate decay rate from spend variance
        spend_variance = np.var(weekly_spend) / np.mean(weekly_spend) if len(weekly_spend) > 1 else 0.5
        decay_rate = min(0.9, max(0.3, spend_variance))
        
        # Estimate saturation point from spend distribution
        saturation_point = np.percentile(weekly_spend, 80) if len(weekly_spend) > 0 else 0.8
        saturation_normalized = min(1.0, saturation_point / np.max(weekly_spend)) if np.max(weekly_spend) > 0 else 0.8
        
        # Generate adstock curve
        curve_data = []
        for i in range(100):
            adstock_effect = max(0, (1 - np.exp(-i * 0.05)) * np.exp(-i * decay_rate * 0.01))
            curve_data.append({'x': i, 'y': adstock_effect})
        
            return {
            'curve': curve_data,
            'parameters': {
                'decayRate': float(decay_rate),
                'maxEffect': float(saturation_normalized),
                'halfLife': int(-np.log(0.5) / decay_rate)
            }
        }
    
    def get_spend_contribution_analysis(self, date_from: Optional[str] = None, 
                                      date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get spend contribution analysis with conversion share"""
        df_filtered = self.filter_data(date_from, date_to, None)
        
        channel_data = df_filtered.groupby('platform').agg({
            'cost': 'sum',
            'sales': 'sum',
            'clicks': 'sum'
        }).reset_index()
        
        total_spend = channel_data['cost'].sum()
        total_conversions = channel_data['clicks'].sum()  # Using clicks as conversions proxy
        
        return [
            {
                'channel': row['platform'],
                'spend': float(row['cost']),
                'percentage': float((row['cost'] / total_spend * 100) if total_spend > 0 else 0),
                'revenue': float(row['sales']),
                'conversions': int(row['clicks']),
                'conversionShare': float((row['clicks'] / total_conversions * 100) if total_conversions > 0 else 0),
                'spendShare': float((row['cost'] / total_spend * 100) if total_spend > 0 else 0)
            }
            for _, row in channel_data.iterrows()
        ]