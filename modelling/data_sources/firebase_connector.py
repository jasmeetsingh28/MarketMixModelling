# In modelling/data_sources/firebase_connector.py

import pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore
from .base_connector import BaseConnector
from config.schemas import FirebaseConfig

class FirebaseConnector(BaseConnector):
    """
    A connector for fetching data from Google Firestore.
    """
    def __init__(self, config: FirebaseConfig):
        self.config = config
        self.db = None
        self._initialize_app()

    def _initialize_app(self):
        """
        Initializes the Firebase Admin SDK, preventing re-initialization.
        """
        # firebase_admin initializes a singleton app; this check prevents errors
        if not firebase_admin._apps:
            print("Initializing Firebase Admin SDK...")
            cred = credentials.Certificate(self.config.credentials_path)
            firebase_admin.initialize_app(cred, {
                'databaseURL': self.config.database_url
            })
        else:
            print("Firebase Admin SDK already initialized.")
        
        # Set the firestore database client
        self.db = firestore.client()

    def connect(self):
        """
        Confirms connection to Firestore. The actual connection is handled
        during initialization.
        """
        if self.db is None:
            raise ConnectionError("Firestore client not initialized. Check credentials.")
        print("Successfully connected to Firestore.")

    def get_data(self) -> pd.DataFrame:
        """
        Fetches all documents from the specified Firestore collection
        and returns them as a Pandas DataFrame.
        """
        if self.db is None:
            self.connect()

        print(f"Fetching data from Firestore collection: '{self.config.collection_name}'")
        
        # Reference the collection and get all documents
        collection_ref = self.db.collection(self.config.collection_name)
        docs = collection_ref.stream()

        # Convert the documents to a list of dictionaries
        data_list = [doc.to_dict() for doc in docs]

        if not data_list:
            raise ValueError(f"No data found in collection '{self.config.collection_name}'.")

        # Convert the list of dictionaries to a DataFrame
        df = pd.DataFrame(data_list)
        
        print(f"Successfully fetched {len(df)} records from Firestore.")
        return df