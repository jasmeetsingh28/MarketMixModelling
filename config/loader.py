import yaml
import os
from .schemas import AppConfig
from pathlib import Path

CONFIG_PATH = Path('/app/config.yaml')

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