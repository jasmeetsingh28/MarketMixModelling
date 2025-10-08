from unittest.mock import MagicMock, call
import io
import pickle
from modelling.models.meridian_model import MeridianModel
from google.api_core.exceptions import NotFound

def test_load_model_success(mocker):
    """
    Tests the successful loading of a model artifact and its metadata.
    It mocks the GCSConnector and deserialization libraries to isolate the logic.
    """
    # 1. Arrange: Mock the dependencies
    mock_gcs_connector = MagicMock()
    fake_model_bytes = b'serialized-model-data'
    fake_metadata_bytes = pickle.dumps({'channels': ['google'], 'adstock_params': {}})

    # Configure the mock connector to return different byte streams for the model and metadata
    mock_gcs_connector.download_blob_to_memory.side_effect = [
        fake_model_bytes,
        fake_metadata_bytes
    ]

    # Mock the actual deserialization functions.
    # The returned object must be a mock that can be passed to other classes.
    mock_model_object = MagicMock()
    mocker.patch('modelling.models.meridian_model.model.load_mmm', return_value=mock_model_object)
    
    # Create a mock config dictionary
    mock_model_config = {
        "model_type": "meridian",
        "channels": ["google", "facebook"],
        "date_range": ("2023-01-01", "2023-12-31"),
        "target_metric": "sales"
    }

    # 2. Act: Instantiate MeridianModel with the mock connector and call the method
    model_loader = MeridianModel(
        config=mock_model_config, 
        gcs_connector=mock_gcs_connector
    )
    loaded = model_loader.load_model(model_version_path='models/v1')

    # 3. Assert: Verify the model was loaded and dependencies were called correctly
    assert loaded is True
    assert model_loader.mmm_model is mock_model_object
    assert model_loader.channels == ['google']
    
    # Verify that download_blob_to_memory was called with the correct positional arguments
    expected_calls = [
        call('models/v1/meridian-model.pkl'),
        call('models/v1/meridian-metadata.pkl')
    ]
    mock_gcs_connector.download_blob_to_memory.assert_has_calls(expected_calls)
