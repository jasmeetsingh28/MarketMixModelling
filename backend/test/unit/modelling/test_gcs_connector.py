import pytest
from unittest.mock import MagicMock
from google.api_core.exceptions import NotFound
from modelling.data_sources.gcs_connector import GCSConnector

def test_download_blob_to_memory_success(mocker):
    """
    Tests the successful download of a blob from GCS.
    It mocks the entire GCS client chain to ensure no real network call is made.
    """
    # 1. Arrange: Mock the GCS client and its nested methods
    mock_storage_client = MagicMock()
    mock_bucket = MagicMock()
    mock_blob = MagicMock()
    fake_blob_content = b'fake-model-bytes-content'

    # Patch the storage.Client to return our mock client instance
    mocker.patch('google.cloud.storage.Client', return_value=mock_storage_client)

    # Configure the mock's return values to simulate the GCS path
    mock_storage_client.bucket.return_value = mock_bucket
    mock_bucket.blob.return_value = mock_blob
    mock_blob.download_as_bytes.return_value = fake_blob_content
    
    # Create a mock config object that mimics the Pydantic model
    mock_gcs_config = MagicMock()
    mock_gcs_config.bucket_name = 'test-bucket'

    # 2. Act: Instantiate our connector with the mock config and call the method
    connector = GCSConnector(config=mock_gcs_config)
    result = connector.download_blob_to_memory(source_blob_name='path/to/blob.pkl')

    # 3. Assert: Verify the result and that the mock methods were called correctly
    assert result == fake_blob_content
    mock_storage_client.bucket.assert_called_once_with('test-bucket')
    mock_bucket.blob.assert_called_once_with('path/to/blob.pkl')
    mock_blob.download_as_bytes.assert_called_once()

def test_download_blob_to_memory_not_found(mocker):
    """
    Tests the case where the requested blob does not exist in GCS.
    It verifies that the GCS exception is correctly propagated.
    """
    # 1. Arrange: Mock the GCS client to raise a NotFound exception
    mock_storage_client = MagicMock()
    mock_bucket = MagicMock()
    mock_blob = MagicMock()

    mocker.patch('google.cloud.storage.Client', return_value=mock_storage_client)
    mock_storage_client.bucket.return_value = mock_bucket
    mock_bucket.blob.return_value = mock_blob
    mock_blob.download_as_bytes.side_effect = NotFound("Blob not found")

    # Create a mock config object
    mock_gcs_config = MagicMock()
    mock_gcs_config.bucket_name = 'test-bucket'

    # 2. Act & Assert: Instantiate and expect a NotFound exception to be raised
    with pytest.raises(NotFound):
        connector = GCSConnector(config=mock_gcs_config)
        connector.download_blob_to_memory(source_blob_name='path/to/nonexistent_blob.pkl')
