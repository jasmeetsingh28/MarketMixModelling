"""
PostgreSQL Data Processing Module for Marketing Analytics
Handles database connections and raw data fetching.
"""

import pandas as pd
import psycopg2
import logging
import getpass

logger = logging.getLogger(__name__)

class DataProcessor:
    """Unified data processor for fetching raw data from PostgreSQL or CSV fallback."""
    
    def __init__(self, fallback_csv_path: str = "modelling/models/SRD_FINAL.csv"):
        """Initializes the database connection with CSV fallback."""
        self.db_config = {
            'host': 'localhost',
            'database': 'marketing_analytics',
            'user': getpass.getuser(),
            'port': 5432
        }
        self.fallback_csv_path = fallback_csv_path
        self.use_database = self._test_connection()
    
    def _test_connection(self):
        """Tests the database connection and logs the row count. Returns True if successful, False if fallback needed."""
        try:
            with psycopg2.connect(**self.db_config) as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT COUNT(*) FROM marketing_data")
                    count = cursor.fetchone()[0]
                    logger.info(f"Database connected successfully. Found {count} rows in marketing_data.")
                    return True
        except Exception as e:
            logger.warning(f"Database connection failed, will use CSV fallback: {e}")
            return False
    
    def _execute_query(self, query: str, params: tuple = None) -> pd.DataFrame:
        """Executes a SQL query and returns the result as a pandas DataFrame."""
        with psycopg2.connect(**self.db_config) as conn:
            try:
                return pd.read_sql_query(query, conn, params=params)
            except Exception as e:
                logger.error(f"Query execution failed: {e}", exc_info=True)
                raise


    def get_marketing_data(self) -> pd.DataFrame:
        """Gets marketing data from database or CSV fallback."""
        if self.use_database:
            try:
                query = "SELECT * FROM marketing_data ORDER BY week"
                return self._execute_query(query)
            except Exception as e:
                logger.warning(f"Database query failed, falling back to CSV: {e}")
                return self._load_from_csv()
        else:
            return self._load_from_csv()
    
    def _load_from_csv(self) -> pd.DataFrame:
        """Load data from CSV file with proper preprocessing."""
        try:
            df = pd.read_csv(self.fallback_csv_path)
            logger.info(f"Loaded {len(df)} rows from CSV: {self.fallback_csv_path}")
            
            # Ensure consistent column names and data types
            if 'week' in df.columns:
                df['week'] = pd.to_datetime(df['week'], format='%d-%m-%Y', errors='coerce')
            
            # Rename 'channel' to 'platform' for consistency with database schema
            if 'channel' in df.columns and 'platform' not in df.columns:
                df['platform'] = df['channel']
            
            return df
        except Exception as e:
            logger.error(f"Failed to load CSV fallback: {e}")
            raise

    def create_df_from_csv(self, csv_path: str) -> pd.DataFrame: 
        """Creates a pandas DataFrame from a CSV file."""
        return pd.read_csv(csv_path)
        
    def create_df_from_query(self, query: str) -> pd.DataFrame: 
        """Creates a pandas DataFrame from a SQL query."""
        return self._execute_query(query)
    
    
