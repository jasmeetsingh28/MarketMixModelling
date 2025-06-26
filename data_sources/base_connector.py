from abc import ABC, abstractmethod
import pandas as pd

class BaseConnector(ABC):
    """
    Abstract base class for data connectors.
    """
    @abstractmethod
    def connect(self):
        """
        Establish connection to the data source.
        """
        pass

    @abstractmethod
    def get_data(self) -> pd.DataFrame:
        """
        Fetch data from the data source.

        Returns:
            pd.DataFrame: A pandas DataFrame containing the data.
        """
        pass 