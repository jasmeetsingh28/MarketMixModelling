from abc import ABC, abstractmethod
import pandas as pd
from pydantic import BaseModel as PydanticBaseModel

class BaseModel(ABC):
    """
    Abstract base class for optimizer models.
    """
    def __init__(self, config: PydanticBaseModel):
        self.config = config
        self.model = None

    @abstractmethod
    def train(self, data: pd.DataFrame):
        """
        Train the model.

        Args:
            data (pd.DataFrame): The input data for training.
        """
        pass

    @abstractmethod
    def predict(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions with the model.

        Args:
            data (pd.DataFrame): The input data for prediction.

        Returns:
            pd.DataFrame: The predictions.
        """
        pass

    @abstractmethod
    def get_optimized_spend(self) -> dict:
        """
        Get the optimized marketing spend.

        Returns:
            dict: A dictionary with optimized spend per channel.
        """
        pass 