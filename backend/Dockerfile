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
COPY output/ ./output

ENV PYTHONPATH /app

# 6. Expose the port the app runs on (Gunicorn will bind to this)
EXPOSE 8000

# 7. Define the command to run your app using gunicorn
# The command to run the application using Gunicorn
# This is more robust for production than running Uvicorn directly.
# The $PORT environment variable is automatically provided by Cloud Run.
CMD gunicorn -w 2 -k uvicorn.workers.UvicornWorker -c gunicorn.conf.py --timeout 300 -b 0.0.0.0:$PORT server:app