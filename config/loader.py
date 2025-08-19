import yaml
import os
from .schemas import AppConfig

def load_config() -> AppConfig:
    """
    Loads configuration from YAML file and validates it.
    """
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    with open(config_path, 'r') as f:
        config_data = yaml.safe_load(f)
    
    return AppConfig(**config_data)

config = load_config() 