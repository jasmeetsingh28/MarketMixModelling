from pydantic import BaseModel
from typing import Dict, Any, Literal, Optional

class FirebaseConfig(BaseModel):
    credentials_path: str
    database_url: str
    collection_name: str

class GCSConfig(BaseModel):
    project_id: str
    bucket_name: str
    file_path: str

class DataSources(BaseModel):
    firebase: Optional[FirebaseConfig] = None
    gcs: Optional[GCSConfig] = None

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

class ModelStorageConfig(BaseModel):
    bucket_name: str
    prefix: str

class PipelineConfig(BaseModel):
    selected_model: Literal['robyn', 'meridian']
    selected_data_source: Literal['gcs', 'firestore']

class AppConfig(BaseModel):
    data_sources: DataSources
    models: ModelsConfig
    model_storage: ModelStorageConfig
    pipeline: PipelineConfig