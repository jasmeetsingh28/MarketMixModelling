from pydantic import BaseModel
from typing import Dict, Any, Literal

class FirebaseConfig(BaseModel):
    credentials_path: str
    database_url: str

class RobynHyperparameters(BaseModel):
    alpha: float
    gamma: float

class RobynConfig(BaseModel):
    hyperparameters: RobynHyperparameters
    iterations: int
    trials: int

class MeridianConfig(BaseModel):
    learning_rate: float
    epochs: int

class ModelsConfig(BaseModel):
    robyn: RobynConfig
    meridian: MeridianConfig

class PipelineConfig(BaseModel):
    selected_model: Literal['robyn', 'meridian']

class AppConfig(BaseModel):
    data_sources: Dict[str, FirebaseConfig]
    models: ModelsConfig
    pipeline: PipelineConfig 