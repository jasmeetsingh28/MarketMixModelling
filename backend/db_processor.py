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
    """PostgreSQL-based data processor for fetching raw data."""
    
    def __init__(self):
        """Initializes the database connection."""
        self.db_config = {
            'host': 'localhost',
            'database': 'marketing_analytics',
            'user': getpass.getuser(),
            'port': 5432
        }
        self._test_connection()
    
    def _test_connection(self):
        """Tests the database connection and logs the row count."""
        try:
            with psycopg2.connect(**self.db_config) as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT COUNT(*) FROM marketing_data")
                    count = cursor.fetchone()[0]
                    logger.info(f"Database connected successfully. Found {count} rows in marketing_data.")
        except Exception as e:
            logger.error(f"Database connection failed: {e}", exc_info=True)
            raise
    
    def _execute_query(self, query: str, params: tuple = None) -> pd.DataFrame:
        """Executes a SQL query and returns the result as a pandas DataFrame."""
        with psycopg2.connect(**self.db_config) as conn:
            try:
                return pd.read_sql_query(query, conn, params=params)
            except Exception as e:
                logger.error(f"Query execution failed: {e}", exc_info=True)
                raise
