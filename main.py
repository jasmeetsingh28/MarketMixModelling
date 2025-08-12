#!/usr/bin/env python3
"""
Cloud Run entrypoint for Marketing Analytics backend
"""
import os
import sys

# Set cloud mode before any imports
os.environ["CLOUD_MODE"] = "true"

# Add paths to sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'backend'))

if __name__ == "__main__":
    import uvicorn
    
    # Get port from environment (Cloud Run sets this)
    port = int(os.environ.get("PORT", 8080))
    
    # Run the server
    uvicorn.run(
        "backend.server:app",
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
