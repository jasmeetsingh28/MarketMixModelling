import os
import sys
from typing import Dict

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_sources import FirebaseConnector
from models import BaseModel, RobynModel, MeridianModel
from config import config

def get_model(model_name: str) -> BaseModel:
    """
    Model factory.
    """
    if model_name == 'robyn':
        return RobynModel(config.models.robyn)
    elif model_name == 'meridian':
        return MeridianModel(config.models.meridian)
    else:
        raise ValueError(f"Unknown model: {model_name}")

def run_mmm_pipeline() -> Dict:
    """
    Runs the MMM pipeline and returns the optimized spend.

    Returns:
        Dict: A dictionary containing the optimized spend.
    """
    # 1. Initialize data source connector
    print("Initializing data source connector...")
    firebase_config = config.data_sources['firebase']
    connector = FirebaseConnector(firebase_config)

    # 2. Fetch data
    print("Fetching data...")
    data = connector.get_data()
    print("Data fetched successfully. Shape:", data.shape)

    # 3. Initialize model
    selected_model_name = config.pipeline.selected_model
    print(f"Initializing {selected_model_name} model...")
    model = get_model(selected_model_name)

    # 4. Train the model
    print(f"Training {selected_model_name} model...")
    model.train(data)

    # 5. Get optimized spend
    print("Getting optimized spend...")
    optimized_spend = model.get_optimized_spend()
    print("Optimized Spend:", optimized_spend)
    return optimized_spend

def main():
    """
    Main function to run the MMM pipeline.
    """
    run_mmm_pipeline()

if __name__ == '__main__':
    main() 