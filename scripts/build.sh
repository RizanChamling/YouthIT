#!/bin/bash

# Exit the script on any error
set -e

echo "=== Starting build process ==="

# Export Git information as environment variables
export GIT_SHA=$(git rev-parse --short HEAD)
export GIT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

echo "Building with:"
echo "Branch: $GIT_BRANCH"
echo "Commit: $GIT_SHA"

# 1) Stop any running containers for a clean slate
docker compose --env-file .env.dev down

# 2) Build the containers
docker compose --env-file .env.dev build

# 3) Start the containers in detached mode
docker compose --env-file .env.dev up -d

echo "=== Build complete. Site is running. ==="
