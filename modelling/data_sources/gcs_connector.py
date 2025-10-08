# In modelling/data_sources/gcs_connector.py
import pandas as pd
from google.cloud import storage
from .base_connector import BaseConnector
from config.schemas import GCSConfig

class GCSConnector(BaseConnector):
    """
    A connector for Google Cloud Storage.
    """
    def __init__(self, config: GCSConfig):
        self.config = config
        self.client = None

    def connect(self):
        """
        Initializes the GCS client.
        """
        print(f"Connecting to GCS with project_id: {self.config.project_id}")
        self.client = storage.Client(project=self.config.project_id)
        print("GCS client initialized.")

    def get_data(self) -> pd.DataFrame:
        """
        Fetch a CSV file from GCS.
        """
        if not self.client:
            self.connect()

        print(f"Fetching data from gs://{self.config.bucket_name}/{self.config.file_path}")
        bucket = self.client.bucket(self.config.bucket_name)
        blob = bucket.blob(self.config.file_path)
        
        # Download the file content into a pandas DataFrame
        try:
            return pd.read_csv(blob.open('r'))
        except Exception as e:
            print(f"Failed to read CSV from GCS: {e}")
            raise

    def download_blob_to_memory(self, source_blob_name: str) -> bytes:
        """
        Downloads a blob from the bucket into memory as bytes.
        
        Args:
            source_blob_name (str): The path to the blob within the GCS bucket.

        Returns:
            bytes: The content of the blob.
        """
        if not self.client:
            self.connect()
        
        bucket = self.client.bucket(self.config.bucket_name)
        blob = bucket.blob(source_blob_name)
        
        print(f"Downloading blob: {source_blob_name} from bucket: {self.config.bucket_name}")
        return blob.download_as_bytes()
