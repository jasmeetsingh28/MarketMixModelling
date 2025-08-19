# In config/config.py

import os
import yaml
from pathlib import Path
from .schemas import AppConfig

def find_project_root(marker: str = 'config.yaml') -> Path:
    """
    Finds the project root by searching upwards for a marker file.
    """
    current_dir = Path(__file__).resolve()
    while current_dir != current_dir.parent:
        if (current_dir / marker).exists():
            return current_dir
        current_dir = current_dir.parent
    raise FileNotFoundError(f"Project root marker '{marker}' not found.")

def load_config() -> AppConfig:
    """
    Loads the configuration from config.yaml and validates it with AppConfig.
    """
    project_root = find_project_root()
    config_path = project_root / 'config.yaml'
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found at: {config_path}")
        
    with open(config_path, 'r') as f:
        config_yaml = yaml.safe_load(f)
        
    return AppConfig(**config_yaml)

# Create a single, globally accessible config instance
config = load_config()