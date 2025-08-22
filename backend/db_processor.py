"""
PostgreSQL Data Processing Module for Marketing Analytics
Handles database connections and raw data fetching.
"""

import pandas as pd
import logging
import getpass
import os

# Make psycopg2 optional for cloud deployment
try:
    import psycopg2
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False
    psycopg2 = None

logger = logging.getLogger(__name__)

class DataProcessor:
    """Unified data processor for fetching raw data from PostgreSQL or CSV fallback."""
    
    def __init__(self, ): #fallback_csv_path: str = None):
        """Initializes the database connection with CSV fallback."""
        self.use_database = False  # Set your desired default behavior
        
        # Set CSV path based on current directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)  # Go up from backend/ to project root
        self.fallback_csv_path = os.path.join(project_root, 'modelling', 'models', 'SRD_FINAL.csv')
        
        logger.info(f"DataProcessor initialized. Fallback CSV path set to: {self.fallback_csv_path}")

        # Set default CSV path relative to project root

        # if fallback_csv_path is None:
        #     # Inside the container, the path is always relative to the /app workdir.
        #     # self.fallback_csv_path = '/app/modelling/models/SRD_FINAL.csv'
        #     # Define the default path first.
        #     default_path = '/app/modelling/models/SRD_FINAL.csv'

        #     # Use the provided path, OR use the default if the provided one is None.
        #     self.fallback_csv_path = fallback_csv_path if fallback_csv_path is not None else default_path

            # # Try to find the project root
            # current_dir = os.path.dirname(os.path.abspath(__file__))
            # project_root = os.path.dirname(current_dir)  # Go up from backend/ to project root
            # fallback_csv_path = os.path.join(project_root, 'modelling', 'models', 'SRD_FINAL.csv')
        
        # self.fallback_csv_path = fallback_csv_path
        
        # Database config - only used if psycopg2 is available
        self.db_config = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'database': os.getenv('DB_NAME', 'marketing_analytics'),
            'user': os.getenv('DB_USER', getpass.getuser()),
            'port': int(os.getenv('DB_PORT', '5432'))
        }
        
        # Only try database connection if psycopg2 is available and not in cloud mode
        cloud_mode = os.getenv('CLOUD_MODE', 'false').lower() == 'true'
        self.use_database = not cloud_mode and PSYCOPG2_AVAILABLE and self._test_connection()
    
    def _test_connection(self):
        """Tests the database connection and logs the row count. Returns True if successful, False if fallback needed."""
        if not PSYCOPG2_AVAILABLE:
            logger.info("psycopg2 not available, using CSV fallback")
            return False
            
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
        if not PSYCOPG2_AVAILABLE:
            raise RuntimeError("psycopg2 not available for database queries")
            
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
                # logger.warning(f"Database query failed, falling back to CSV: {e}")
                logger.info("Database use is disabled, proceeding to load from CSV.")
                return self._load_from_csv()
        else:
            return self._load_from_csv()
    
    def _load_from_csv(self) -> pd.DataFrame:
        """Load data from CSV file with proper preprocessing."""
        try:
            logger.info(f"Attempting to load data from CSV: {self.fallback_csv_path}")
            if self.fallback_csv_path is None:
                raise ValueError("CSV path is None, cannot read file.")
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
    
    
