import os
from server import app
from modelling.models.meridian_model import MeridianModel
from db_processor import DataProcessor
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
        dp = DataProcessor()
        training_data_df = dp.get_marketing_data()
        logger.info(f"Loaded {len(training_data_df)} rows for training.")

        # 2. Create config
        config = {
            "model_type": "meridian",
            "channels": list(training_data_df['platform'].unique()),
            "date_range": (str(training_data_df['week'].min()), str(training_data_df['week'].max())),
            "target_metric": "sales"
        }

        # 3. Try to load existing model first
        model = MeridianModel(config)
        latest_model_path = MeridianModel.find_latest_model()

        if latest_model_path and model.load_model(latest_model_path):
            logger.info(f"Loaded existing Meridian model from: {latest_model_path}")
        else:
            logger.info("No saved model found. Training new Meridian model...")
            model._build_model(training_data_df)
            model._fit_model(training_data_df)
            model_path = model.save_model()
            logger.info(f"Meridian model trained and saved to: {model_path}")
        
        # 4. Attach the single, trained model to the app's state
        # This makes it available to all worker processes.
        app.state.meridian_model_instance = model
        app.state.training_data_df = training_data_df 

    except Exception as e:
        logger.error(f"FATAL: Could not load/train model during Gunicorn startup. Error: {e}", exc_info=True)
        app.state.meridian_model_instance = None