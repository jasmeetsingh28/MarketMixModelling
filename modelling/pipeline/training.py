import os
import sys
from typing import Dict
import pickle
# from data_sources import FirebaseConnector, GCSConnector
from models import BaseModel, RobynModel, MeridianModel
from config import config
from google.cloud import storage

# You can now access settings like this:
bucket = config.model_storage.bucket_name
model_to_use = config.pipeline.selected_model

def get_model() -> BaseModel:
    """
    Model factory.
    """

    model_name = config.pipeline.selected_model

    if model_name == 'robyn':
        return RobynModel(config.models.robyn)
    elif model_name == 'meridian':
        return MeridianModel(config.models.meridian)
    else:
        raise ValueError(f"Unknown model: {model_name}")
    
def get_data_connector():
    """
    Data source factory.
    """

    source_name = config.pipeline.selected_data_source
    print(f"Initializing '{source_name}' data source connector...")

    # Safely get the specific config for the selected source
    source_config = getattr(config.data_sources, source_name, None)

    if source_config is None:
        raise ValueError(f"Configuration for data source '{source_name}' not found.")

    if source_name == 'firebase':
        from data_sources.firebase_connector import FirebaseConnector
        return FirebaseConnector(config.data_sources.firebase)
    elif source_name == 'gcs':
        from data_sources.gcs_connector import GCSConnector
        return GCSConnector(config.data_sources.gcs)
    else:
        raise ValueError(f"Unknown data source: {source_name}")

def save_model_to_gcs(model: MeridianModel):
    model_config = config.model_storage
    model.save_model(
        bucket_name=model_config.bucket_name,
        model_prefix=model_config.prefix # e.g., 'meridian'
    )

def run_mmm_pipeline() -> Dict:
    """
    Runs the MMM pipeline and returns the optimized spend.

    Returns:
        Dict: A dictionary containing the optimized spend.
    """
    # 1. Initialize data source connector
    print("Initializing data source connector...")
    
    connector = get_data_connector()

    # 2. Fetch data
    print("Fetching data...")
    data = connector.get_data()
    print("Data fetched successfully. Shape:", data.shape)

    # 3. Initialize model
    model = get_model()

    # 4. Train the model
    print(f"Training model...")
    model._build_model(data)
    model._fit_model(data)

    # 5. Save Trained model to GCS
    save_model_to_gcs(model)

if __name__ == '__main__':
    run_mmm_pipeline()