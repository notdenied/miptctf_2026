FROM node:slim

ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies: nginx, python3, chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
    nginx \
    python3 \
    python3-pip \
    python3-venv \
    chromium \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir aiohttp

ENV PATH="/opt/venv/bin:$PATH"

# Config
# ENV FLAG="MIPT{56343b01}"
ENV FLAG="MIPT{56343b0}"
ENV ADMIN_COOKIE="SECRET_KEY{f12d805c6a88179ae70bce68c317b982}"
ENV SECRET_KEY="SECRET_KEY{7b1a16b0a952f15106b732a7ebcad067}"
ENV APP_HOST="127.0.0.1"

EXPOSE 8080

# Copy nginx config
COPY nginx.conf /etc/nginx/nginx.conf

# Copy proxy
COPY proxy.py /app/proxy.py

# Copy node app
COPY app/ /app/node/

WORKDIR /app/node
RUN npm install --production

# Copy startup script
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

CMD ["/app/start.sh"]
