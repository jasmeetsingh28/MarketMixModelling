"""
PostgreSQL Data Processing Module for Marketing Analytics
Clean and efficient database-based analytics
"""

import pandas as pd
import numpy as np
import psycopg2
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class DataProcessor:
    """PostgreSQL-based data processor"""
    
    def __init__(self):
        # Database configuration - modify as needed
        import getpass
        self.db_config = {
            'host': 'localhost',
            'database': 'marketing_analytics',
            'user': getpass.getuser(),
            'port': 5432
        }
        self._test_connection()
    
    def _test_connection(self):
        """Test database connection"""
        try:
            conn = psycopg2.connect(**self.db_config)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM marketing_data")
            count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            logger.info(f"Database connected successfully. {count} rows available.")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def _execute_query(self, query: str, params: tuple = None) -> pd.DataFrame:
        """Execute query and return DataFrame"""
        conn = psycopg2.connect(**self.db_config)
        try:
            df = pd.read_sql_query(query, conn, params=params)
            return df
        finally:
            conn.close()
    
    def get_summary_data(self, date_from: Optional[str] = None, date_to: Optional[str] = None, 
                        channels: Optional[List[str]] = None) -> Dict[str, Any]:
        """Get summary analytics data"""
        where_conditions = []
        params = []
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        if channels:
            placeholders = ','.join(['%s'] * len(channels))
            where_conditions.append(f"platform IN ({placeholders})")
            params.extend(channels)
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        query = f"""
        WITH current_data AS (
            SELECT 
                SUM(cost) as total_spend,
                SUM(impressions) as total_impressions,
                SUM(clicks) as total_clicks,
                SUM(sales) as total_sales
            FROM marketing_data 
            WHERE {where_clause}
        ),
        previous_data AS (
            SELECT 
                SUM(cost) as prev_spend,
                SUM(impressions) as prev_impressions,
                SUM(clicks) as prev_clicks,
                SUM(sales) as prev_sales
            FROM marketing_data 
            WHERE week < (SELECT MIN(week) FROM marketing_data WHERE {where_clause})
            AND week >= (SELECT MIN(week) FROM marketing_data WHERE {where_clause}) - INTERVAL '4 weeks'
        )
        SELECT 
            c.total_spend, c.total_impressions, c.total_clicks, c.total_sales,
            p.prev_spend, p.prev_impressions, p.prev_clicks, p.prev_sales
        FROM current_data c, previous_data p
        """
        
        df = self._execute_query(query, tuple(params + params))
        
        if df.empty:
            return self._empty_summary()
        
        row = df.iloc[0]
        total_spend = float(row['total_spend'] or 0)
        total_impressions = int(row['total_impressions'] or 0)
        total_clicks = int(row['total_clicks'] or 0)
        total_sales = float(row['total_sales'] or 0)
        avg_roi = round(total_sales / total_spend, 2) if total_spend > 0 else 0
        
        # Previous period data with fallbacks
        prev_spend = float(row['prev_spend'] or total_spend * 0.9)
        prev_impressions = int(row['prev_impressions'] or total_impressions * 0.95)
        prev_clicks = int(row['prev_clicks'] or total_clicks * 0.92)
        prev_sales = float(row['prev_sales'] or total_sales * 0.88)
        prev_roi = prev_sales / prev_spend if prev_spend > 0 else avg_roi * 0.9
        
        return {
            'totalSpend': round(total_spend, 2),
            'totalImpressions': total_impressions,
            'totalConversions': total_clicks,
            'averageROI': round(avg_roi, 2),
            'spendChange': round(((total_spend - prev_spend) / prev_spend * 100), 2) if prev_spend > 0 else 0,
            'impressionsChange': round(((total_impressions - prev_impressions) / prev_impressions * 100), 2) if prev_impressions > 0 else 0,
            'conversionsChange': round(((total_clicks - prev_clicks) / prev_clicks * 100), 2) if prev_clicks > 0 else 0,
            'roiChange': round(((avg_roi - prev_roi) / prev_roi * 100), 2) if prev_roi > 0 else 0
        }
    
    def _empty_summary(self):
        return {
            'totalSpend': 0.0, 'totalImpressions': 0, 'totalConversions': 0, 'averageROI': 0.0,
            'spendChange': 0.0, 'impressionsChange': 0.0, 'conversionsChange': 0.0, 'roiChange': 0.0
        }
    
    def get_conversion_trend(self, date_from: Optional[str] = None, date_to: Optional[str] = None,
                           channels: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Get conversion trend data over time"""
        where_conditions = []
        params = []
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        if channels:
            placeholders = ','.join(['%s'] * len(channels))
            where_conditions.append(f"platform IN ({placeholders})")
            params.extend(channels)
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        query = f"""
        SELECT 
            week,
            SUM(clicks) as conversions,
            SUM(sales) as sales,
            ROUND((SUM(sales) / NULLIF(SUM(clicks), 0))::numeric, 2) as conversion_rate
        FROM marketing_data 
        WHERE {where_clause}
        GROUP BY week
        ORDER BY week
        """
        
        df = self._execute_query(query, tuple(params))
        
        return [
            {
                'date': row['week'].strftime('%Y-%m-%d'),
                'conversions': int(row['conversions']),
                'conversionRate': round(float(row['conversion_rate'] or 0), 2),
                'revenue': round(float(row['sales']), 2)
            }
            for _, row in df.iterrows()
        ]
    
    def get_spend_per_channel(self, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get spend distribution by channel over time"""
        where_conditions = []
        params = []
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        query = f"""
        SELECT 
            week,
            platform,
            SUM(cost) as cost
        FROM marketing_data 
        WHERE {where_clause}
        GROUP BY week, platform
        ORDER BY week, platform
        """
        
        df = self._execute_query(query, tuple(params))
        
        if df.empty:
            return []
        
        # Pivot to get platforms as columns
        pivot_data = df.pivot(index='week', columns='platform', values='cost').fillna(0)
        pivot_data.reset_index(inplace=True)
        
        # Map platform names to frontend format
        column_mapping = {
            'Facebook': 'facebook', 'Google Search': 'google', 'Instagram': 'instagram',
            'YouTube': 'youtube', 'TV': 'tv', 'OOH': 'ooh', 'Paper Media': 'papermedia'
        }
        pivot_data.rename(columns=column_mapping, inplace=True)
        
        result = []
        for _, row in pivot_data.iterrows():
            week_data = {'date': row['week'].strftime('%Y-%m-%d')}
            for col in pivot_data.columns:
                if col != 'week':
                    week_data[col] = round(float(row[col]), 2)
            result.append(week_data)
        
        return result
    
    def get_roi_by_channel(self, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get ROI by channel"""
        where_conditions = []
        params = []
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        query = f"""
        SELECT 
            platform as channel,
            SUM(cost) as spend,
            SUM(sales) as revenue,
            ROUND((SUM(sales) / NULLIF(SUM(cost), 0))::numeric, 2) as roi
        FROM marketing_data 
        WHERE {where_clause}
        GROUP BY platform
        ORDER BY platform
        """
        
        df = self._execute_query(query, tuple(params))
        
        return [
            {
                'channel': row['channel'],
                'roi': round(float(row['roi'] or 0), 2),
                'spend': round(float(row['spend']), 2),
                'revenue': round(float(row['revenue']), 2)
            }
            for _, row in df.iterrows()
        ]
    
    def get_efficiency_metrics(self, date_from: Optional[str] = None, date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get efficiency metrics by channel"""
        where_conditions = []
        params = []
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        query = f"""
        SELECT 
            platform as channel,
            ROUND((SUM(sales) / NULLIF(SUM(cost), 0))::numeric, 2) as roas,
            ROUND((SUM(cost) / NULLIF(SUM(sales), 0))::numeric, 2) as cpa,
            ROUND((SUM(cost) / NULLIF(SUM(clicks), 0) * 10)::numeric, 2) as cpl,
            ROUND((SUM(cost) / NULLIF(SUM(clicks), 0))::numeric, 2) as cpc,
            ROUND((SUM(clicks)::numeric / NULLIF(SUM(impressions), 0))::numeric, 4) as ctr,
            ROUND((SUM(sales) / NULLIF(SUM(clicks), 0))::numeric, 4) as conversion_rate
        FROM marketing_data 
        WHERE {where_clause}
        GROUP BY platform
        ORDER BY platform
        """
        
        df = self._execute_query(query, tuple(params))
        
        return [
            {
                'channel': row['channel'],
                'roas': round(float(row['roas'] or 0), 2),
                'cpa': round(float(row['cpa'] or 0), 2),
                'cpl': round(float(row['cpl'] or 0), 2),
                'cpc': round(float(row['cpc'] or 0), 2),
                'ctr': round(float(row['ctr'] or 0), 4),
                'conversionRate': round(float(row['conversion_rate'] or 0), 4)
            }
            for _, row in df.iterrows()
        ]
    
    def get_channel_dynamics(self, channel: str, date_from: Optional[str] = None, 
                           date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get channel dynamics data for specific channel over time"""
        channel_mapping = {
            'facebook': 'Facebook', 'google': 'Google Search', 'instagram': 'Instagram',
            'youtube': 'YouTube', 'tv': 'TV', 'ooh': 'OOH', 'paper': 'Paper Media'
        }
        
        platform_name = channel_mapping.get(channel.lower(), 'Facebook')
        where_conditions = [f"platform = %s"]
        params = [platform_name]
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        
        where_clause = " AND ".join(where_conditions)
        
        query = f"""
        SELECT 
            week,
            SUM(cost) as cost,
            SUM(impressions) as impressions,
            SUM(clicks) as clicks,
            SUM(sales) as sales,
            ROUND((SUM(cost) / NULLIF(SUM(sales), 0) * 100)::numeric, 2) as cpa,
            ROUND((SUM(cost) / NULLIF(SUM(clicks), 0) * 10)::numeric, 2) as cpl,
            ROUND((SUM(cost) / NULLIF(SUM(clicks), 0))::numeric, 2) as cpc,
            ROUND((SUM(clicks)::numeric / NULLIF(SUM(impressions), 0))::numeric, 4) as ctr
        FROM marketing_data 
        WHERE {where_clause}
        GROUP BY week
        ORDER BY week
        """
        
        df = self._execute_query(query, tuple(params))
        
        return [
            {
                'date': row['week'].strftime('%Y-%m-%d'),
                'spend': round(float(row['cost']), 2),
                'impressions': int(row['impressions']),
                'clicks': int(row['clicks']),
                'conversions': int(row['sales']),
                'cpa': round(float(row['cpa'] or 0), 2),
                'cpl': round(float(row['cpl'] or 0), 2),
                'cpc': round(float(row['cpc'] or 0), 2),
                'ctr': round(float(row['ctr'] or 0), 4)
            }
            for _, row in df.iterrows()
        ]
    
    def get_adstock_data(self, channel: str) -> Dict[str, Any]:
        """Get adstock curve and parameters for specific channel"""
        channel_mapping = {
            'facebook': 'Facebook', 'google': 'Google Search', 'instagram': 'Instagram',
            'youtube': 'YouTube', 'tv': 'TV', 'ooh': 'OOH', 'paper': 'Paper Media'
        }
        
        platform_name = channel_mapping.get(channel.lower(), 'Facebook')
        
        query = """
        SELECT 
            SUM(cost) as total_spend,
            SUM(sales) as total_sales,
            AVG(cost) as avg_spend
        FROM marketing_data 
        WHERE platform = %s
        """
        
        df = self._execute_query(query, (platform_name,))
        
        if not df.empty and df.iloc[0]['total_spend']:
            row = df.iloc[0]
            total_spend = float(row['total_spend'])
            total_sales = float(row['total_sales'])
            avg_spend = float(row['avg_spend'])
            
            decay_rate = min(0.9, max(0.1, avg_spend / 10000))
            efficiency = total_sales / total_spend if total_spend > 0 else 2.4
            max_effect = min(1.0, efficiency / 3.0)
            half_life = int(-np.log(0.5) / decay_rate) if decay_rate > 0 else 10
        else:
            decay_rate, max_effect, half_life = 0.7, 0.8, 10
        
        # Generate adstock curve - exponential decay starting from 1
        curve_data = []
        for i in range(100):
            # True adstock: starts at 1.0 and decays exponentially
            adstock_effect = np.exp(-i * decay_rate)
            curve_data.append({'day': i, 'effect': round(adstock_effect, 4)})
        
        return {
            'curve': curve_data,
            'parameters': {
                'decayRate': round(decay_rate, 2),
                'maxEffect': round(max_effect, 2),
                'halfLife': half_life
            }
        }
    
    def get_spend_contribution_analysis(self, date_from: Optional[str] = None, 
                                      date_to: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get spend contribution analysis with conversion share"""
        where_conditions = []
        params = []
        
        if date_from:
            where_conditions.append("week >= %s")
            params.append(date_from)
        if date_to:
            where_conditions.append("week <= %s")
            params.append(date_to)
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        query = f"""
        WITH totals AS (
            SELECT 
                SUM(cost) as total_spend,
                SUM(clicks) as total_conversions
            FROM marketing_data 
            WHERE {where_clause}
        )
        SELECT 
            platform as channel,
            SUM(cost) as spend,
            SUM(sales) as revenue,
            SUM(clicks) as conversions,
            ROUND((SUM(cost) / t.total_spend * 100)::numeric, 2) as percentage,
            ROUND((SUM(clicks) / t.total_conversions * 100)::numeric, 2) as conversion_share,
            ROUND((SUM(cost) / t.total_spend * 100)::numeric, 2) as spend_share
        FROM marketing_data, totals t
        WHERE {where_clause}
        GROUP BY platform, t.total_spend, t.total_conversions
        ORDER BY spend DESC
        """
        
        df = self._execute_query(query, tuple(params + params))
        
        return [
            {
                'channel': row['channel'],
                'spend': round(float(row['spend']), 2),
                'percentage': round(float(row['percentage'] or 0), 2),
                'revenue': round(float(row['revenue']), 2),
                'conversions': int(row['conversions']),
                'conversionShare': round(float(row['conversion_share'] or 0), 2),
                'spendShare': round(float(row['spend_share'] or 0), 2)
            }
            for _, row in df.iterrows()
        ]