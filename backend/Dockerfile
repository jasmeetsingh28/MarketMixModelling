# 1. Use an official Python runtime as a parent image
# Using a specific version is better for reproducibility
FROM python:3.11-slim

# 2. Set the working directory in the container
WORKDIR /app

# 3. Copy the dependency file from the backend directory
COPY backend/requirements.txt .

# 4. Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the backend and modelling code into the container
# This is the key part for your monorepo structure
COPY backend/ .
COPY modelling/ ./modelling

# 6. Make port 8080 available to the world outside this container
# Cloud Run expects the container to listen on the port defined by the PORT env var.
# 8080 is the default.
EXPOSE 8080

# 7. Define the command to run your app using gunicorn
CMD gunicorn -w 2 -k uvicorn.workers.UvicornWorker --timeout 3600 -b 0.0.0.0:$PORT server:app