#!/bin/bash
# Pull latest code
git pull origin main

# Build docker image
docker build -t fastapi_app .

# Stop old container if exists
docker stop fastapi_app || true
docker rm fastapi_app || true

# Run new container
docker run -d -p 8000:8000 --name fastapi_app fastapi_app
