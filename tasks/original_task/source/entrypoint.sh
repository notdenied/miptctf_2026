#!/bin/bash
set -e

# Start nginx
nginx

# Launch Dev instance
echo "Starting DEV instance on port 8000..."
export APP_PORT=8000
export IS_PROD=false
su app -c "python3 app.py" &

# Launch Prod instance
echo "Starting PROD instance on port 8001..."
export APP_PORT=8001
export IS_PROD=true
exec su app -c "python3 app.py"
