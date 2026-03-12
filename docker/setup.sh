#!/usr/bin/env bash
set -e

SRC_DIR="$PWD/certs"
DST_DIR="/etc/docker/ssl"

echo "[+] Creating docker ssl directory"
sudo mkdir -p $DST_DIR

echo "[+] Copying certificates"
sudo cp $SRC_DIR/ca/ca.pem $DST_DIR/ca.pem
sudo cp $SRC_DIR/server/cert.pem $DST_DIR/server-cert.pem
sudo cp $SRC_DIR/server/key.pem $DST_DIR/server-key.pem

echo "[+] Fixing permissions"
sudo chmod 644 $DST_DIR/ca.pem
sudo chmod 644 $DST_DIR/server-cert.pem
sudo chmod 600 $DST_DIR/server-key.pem

echo "[+] Installing systemd service"

sudo mkdir -p /etc/systemd/system/docker.service.d
sudo tee /etc/systemd/system/docker.service.d/override.conf > /dev/null <<'EOF'
[Service]
ExecStart=
ExecStart=/usr/bin/dockerd \
  --host=unix:///var/run/docker.sock \
  --host=tcp://0.0.0.0:2376 \
  --tlsverify \
  --tlscacert=/etc/docker/ssl/ca.pem \
  --tlscert=/etc/docker/ssl/server-cert.pem \
  --tlskey=/etc/docker/ssl/server-key.pem
EOF

echo "[+] Restarting docker"
sudo systemctl daemon-reload
sudo systemctl restart docker

echo "[+] Docker status:"
sudo systemctl status docker --no-pager
