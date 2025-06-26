from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sys
import os
from typing import Dict

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipeline.run_pipeline import run_mmm_pipeline

class PipelineResponse(BaseModel):
    status: str
    optimized_spend: Dict[str, float]

app = FastAPI()

@app.post('/run-pipeline', response_model=PipelineResponse)
def run_pipeline_endpoint():
    """
    API endpoint to run the MMM pipeline.
    
    This endpoint triggers the end-to-end Marketing Mix Modeling pipeline,
    which includes fetching data, training a model, and calculating the
    optimized marketing spend. The model used is determined by the
    central configuration file.
    """
    try:
        optimized_spend = run_mmm_pipeline()
        return {
            "status": "success",
            "optimized_spend": optimized_spend
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5001) 