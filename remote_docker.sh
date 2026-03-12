[ -f .env ] && source .env
: "${DOCKER_IP:?DOCKER_IP variable is not set}"
docker --tlsverify --tlscacert=docker/certs/ca/ca.pem --tlscert=docker/certs/client/cert.pem --tlskey=docker/certs/client/key.pem -H "tcp://$DOCKER_IP:2376" $@
