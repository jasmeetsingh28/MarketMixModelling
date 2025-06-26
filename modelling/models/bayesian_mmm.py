from abc import abstractmethod
import pandas as pd
from .base_model import BaseModel
from pydantic import BaseModel as PydanticBaseModel

class BayesianMMM(BaseModel):
    """
    Abstract base class for Bayesian Marketing Mix Models.
    
    This class provides a shared structure for models that use
    Bayesian inference (e.g., via PyMC or Stan).
    """
    def __init__(self, config: PydanticBaseModel):
        super().__init__(config)

    def train(self, data: pd.DataFrame):
        """
        Orchestrates the training flow for a Bayesian model.
        The concrete model only needs to define the model structure
        and the fitting procedure.
        """
        print("--- Running Bayesian MMM Training Flow ---")
        
        # 1. Build the statistical model (e.g., define priors)
        self._build_model(data)
        print("Statistical model built.")

        # 2. Fit the model to the data (e.g., run MCMC sampling)
        self._fit_model(data)
        print("Model fitting complete.")
        print("--- Bayesian MMM Training Flow Finished ---")

    @abstractmethod
    def _build_model(self, data: pd.DataFrame):
        """
        Define the statistical model structure.
        This is where you would define priors and the model's likelihood.
        """
        pass

    @abstractmethod
    def _fit_model(self, data: pd.DataFrame):
        """
        Fit the model to the data.
        This is where you would run the sampler (e.g., MCMC).
        The resulting trained model/trace should be stored in `self.model`.
        """
        pass 