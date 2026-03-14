#!/bin/bash
set -e

echo "[*] Starting nginx..."
nginx -c /etc/nginx/nginx.conf

echo "[*] Starting python proxy on port 8080..."
python3 /app/proxy.py &

echo "[*] Starting node app on port 3000..."
cd /app/node
exec node app.js
