from abc import abstractmethod
import pandas as pd
from .base_model import BaseModel
from pydantic import BaseModel as PydanticBaseModel

class MachineLearningMMM(BaseModel):
    """
    Abstract base class for Machine Learning-based Marketing Mix Models.
    
    This class provides a shared structure for models that use
    regression techniques like Ridge, Lasso, etc.
    """
    def __init__(self, config: PydanticBaseModel):
        super().__init__(config)

    def train(self, data: pd.DataFrame):
        """
        Orchestrates the training flow for a machine learning model.
        """
        print("--- Running Machine Learning MMM Training Flow ---")
        
        # 1. Preprocess data and perform feature engineering
        processed_data = self._preprocess_data(data)
        print("Data preprocessing complete.")

        # 2. Tune hyperparameters
        best_hyperparams = self._tune_hyperparameters(processed_data)
        print(f"Hyperparameter tuning complete. Best params: {best_hyperparams}")

        # 3. Train the final model with the best hyperparameters
        self._train_final_model(processed_data, best_hyperparams)
        print("Final model training complete.")
        print("--- Machine Learning MMM Training Flow Finished ---")

    @abstractmethod
    def _preprocess_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Perform any necessary data preprocessing and feature engineering.
        """
        pass

    @abstractmethod
    def _tune_hyperparameters(self, data: pd.DataFrame) -> dict:
        """
        Perform hyperparameter tuning (e.g., for regularization).
        Should return a dictionary of the best parameters found.
        """
        pass

    @abstractmethod
    def _train_final_model(self, data: pd.DataFrame, hyperparams: dict):
        """
        Train the final model using the best hyperparameters.
        The resulting trained model object should be stored in `self.model`.
        """
        pass 