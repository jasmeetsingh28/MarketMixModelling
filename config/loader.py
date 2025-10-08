import yaml
import os
from .schemas import AppConfig
from pathlib import Path

# Prioritize the environment variable for testing, but fall back to the
# default path for production inside the Docker container.
config_file_path = os.getenv('CONFIG_PATH', '/app/config.yaml')
CONFIG_PATH = Path(config_file_path)

def load_config() -> AppConfig:
    """
    Loads configuration from YAML file and validates it.
    """
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Configuration file not found at: {CONFIG_PATH}")
        
    with open(CONFIG_PATH, 'r') as f:
        config_yaml = yaml.safe_load(f)
        
    return AppConfig(**config_yaml)

config = load_config() 