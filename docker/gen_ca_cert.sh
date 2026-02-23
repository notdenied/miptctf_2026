mkdir -p certs && cd certs
mkdir -p ca

openssl genrsa -out ca/key.pem 4096
openssl req -new -x509 -days 3650 -key ca/key.pem -sha256 -subj "/CN=my-docker-ca" -out ca/ca.pem

cd -
