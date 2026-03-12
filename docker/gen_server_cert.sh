#!/usr/bin/env bash
set -euo pipefail

: "${IP:?IP variable is not set}"

cd certs

mkdir -p server

# серверный ключ + CSR
openssl genrsa -out server/key.pem 4096
openssl req -new -key server/key.pem -subj "/CN=$IP" -out server/server.csr

# файл с расширениями SAN
cat > server/server-ext.cnf <<EOF
basicConstraints=CA:FALSE
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = IP:$IP,DNS:localhost
EOF

# подписать CSR корневым CA, добавив SAN
openssl x509 -req -in server/server.csr -CA ca/ca.pem -CAkey ca/key.pem -CAcreateserial \
  -out server/cert.pem -days 3650 -sha256 -extfile server/server-ext.cnf

cd -
