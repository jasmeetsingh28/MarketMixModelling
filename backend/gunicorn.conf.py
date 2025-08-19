import os
import sys

# This allows Gunicorn to find the 'server' module.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from server import app

from modelling.models.meridian_model import MeridianModel
from db_processor import DataProcessor
from modelling.data_sources.gcs_connector import GCSConnector
from config import config
import logging

# Basic Gunicorn settings
bind = f"0.0.0.0:{os.getenv('PORT', '8080')}"
workers = int(os.getenv('WORKERS', '2'))
worker_class = "uvicorn.workers.UvicornWorker"
timeout = 300

# --- One-Time Startup Logic ---
def on_starting(server):
    """
    This hook is called once in the master process before any workers are spawned.
    This is the ideal place to load/train your model.
    """
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    logger.info("Gunicorn master process starting: Initializing model...")

    try:
        # 1. Initialize data processor and load data
        connector = GCSConnector(config.data_sources.gcs)
        training_data_df = connector.get_data()
        # dp = DataProcessor()
        # training_data_df = dp.get_marketing_data()
        logger.info(f"Loaded {len(training_data_df)} rows for training.")

         # Store the loaded DataFrame in the app's state
        app.state.training_data_df = training_data_df
        logger.info(f"Successfully loaded {len(training_data_df)} rows of SRD data.")
    except Exception as e:
        logger.error(f"FATAL: Could not load SRD data from GCS. Error: {e}", exc_info=True)
        app.state.training_data_df = None

    try:
        logger.info("Loading pre-trained model from GCS...")
        latest_version = MeridianModel.find_latest_model_version(
            bucket_name=config.model_storage.bucket_name,
            model_prefix=config.model_storage.prefix
        )

        model_config = {
            "model_type": config.models.meridian,
            "channels": list(training_data_df['platform'].unique()),
            "date_range": (str(training_data_df['week'].min()), str(training_data_df['week'].max())),
            "target_metric": "sales"
            }

        if latest_version > 0:
            logger.info(f"Found latest model version: v{latest_version}")
            model_version_path = f"{config.model_storage.prefix}/v{latest_version}"
            
            model = MeridianModel(model_config)
            loaded = model.load_model(
                bucket_name=config.model_storage.bucket_name,
                model_version_path=model_version_path
            )
            if loaded:
                app.state.meridian_model_instance = model
            else:
                 app.state.meridian_model_instance = None
        else:
            logger.warning("No saved model versions found in GCS.")
            app.state.meridian_model_instance = None
    except Exception as e:
        logger.error(f"FATAL: Could not load model from GCS. Error: {e}", exc_info=True)
        app.state.meridian_model_instance = None