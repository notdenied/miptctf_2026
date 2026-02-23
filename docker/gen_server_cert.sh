cd certs

mkdir -p server

# серверный ключ + CSR
openssl genrsa -out server/key.pem 4096
openssl req -new -key server/key.pem -subj "/CN=93.175.13.200" -out server/server.csr

# файл с расширениями SAN
cat > server/server-ext.cnf <<EOF
basicConstraints=CA:FALSE
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = serverAuth
subjectAltName = IP:93.175.13.200,DNS:localhost
EOF

# подписать CSR корневым CA, добавив SAN
openssl x509 -req -in server/server.csr -CA ca/ca.pem -CAkey ca/key.pem -CAcreateserial \
  -out server/cert.pem -days 3650 -sha256 -extfile server/server-ext.cnf

cd -
