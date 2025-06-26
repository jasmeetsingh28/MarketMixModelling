# Marketing Analytics Pipeline

This project provides a modular and extensible pipeline for Marketing Mix Modeling (MMM), designed with MLOps best practices in mind. It is built to be configuration-driven, easily extensible, and ready for deployment as a containerized service.

## Features

- **Modular Architecture**: Separate components for data sources, models, and API.
- **Configuration-Driven**: All settings are managed in a single `config/config.yaml` file. Use Pydantic for robust validation.
- **Swappable Models**: Easily switch between different MMM models (e.g., Robyn, Meridian) via configuration.
- **API Interface**: A FastAPI application exposes the pipeline via a REST API.
- **Deployment-Ready**: Includes a `Dockerfile` for easy containerization and deployment.

## Project Structure

```
marketing-analytics/
├── api/
│   └── app.py              # FastAPI application
├── config/
│   ├── __init__.py
│   ├── config.yaml         # All pipeline configurations
│   ├── loader.py           # Configuration loader and validator
│   └── schemas.py          # Pydantic schemas for config validation
├── data_sources/
│   ├── __init__.py
│   ├── base_connector.py   # Abstract base class for data connectors
│   └── firebase_connector.py # Placeholder for Firebase connector
├── models/
│   ├── __init__.py
│   ├── base_model.py       # Abstract base class for models
│   ├── meridian_model.py   # Placeholder for Meridian-like model
│   └── robyn_model.py      # Placeholder for Robyn-like model
├── pipeline/
│   └── run_pipeline.py     # Main pipeline orchestration logic
├── notebooks/              # For experimental notebooks
├── scripts/                # For utility scripts
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Getting Started

### Prerequisites

- Python 3.8+
- [Pip](https://pip.pypa.io/en/stable/installation/)

### Configuration

1.  Navigate to `marketing-analytics/config/config.yaml`.
2.  Adjust the settings as needed:
    -   `pipeline.selected_model`: Choose between `robyn` and `meridian`.
    -   `models.*`: Tune the hyperparameters for each model.
    -   `data_sources.*`: Update connection details for your data sources.

### Local Execution

1.  **Install dependencies:**
    ```bash
    pip install -r marketing-analytics/requirements.txt
    ```

2.  **Run the pipeline directly (for testing):**
    ```bash
    python marketing-analytics/pipeline/run_pipeline.py
    ```

3.  **Run the API server:**
    ```bash
    uvicorn marketing-analytics.api.app:app --host 127.0.0.1 --port 5001 --reload
    ```

4.  **Trigger the pipeline via API:**
    ```bash
    curl -X POST http://127.0.0.1:5001/run-pipeline
    ```

### Docker Execution

1.  **Build the Docker image:**
    ```bash
    docker build -t mmm-pipeline .
    ```

2.  **Run the Docker container:**
    ```bash
    docker run -p 5001:5001 mmm-pipeline
    ```

3.  **Trigger the pipeline via API:**
    ```bash
    curl -X POST http://127.0.0.1:5001/run-pipeline
    ```