cd certs

mkdir -p client

openssl genrsa -out client/key.pem 4096
openssl req -subj "/CN=client" -new -key client/key.pem -out client/client.csr

# файл для клиентского использования (clientAuth)
cat > client/client-ext.cnf <<EOF
basicConstraints=CA:FALSE
keyUsage = digitalSignature, keyEncipherment
extendedKeyUsage = clientAuth
EOF

openssl x509 -req -in client/client.csr -CA ca/ca.pem -CAkey ca/key.pem -CAcreateserial \
  -out client/cert.pem -days 3650 -sha256 -extfile client/client-ext.cnf

cd -
