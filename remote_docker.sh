docker --tlsverify --tlscacert=docker/certs/ca/ca.pem --tlscert=docker/certs/client/cert.pem --tlskey=docker/certs/client/key.pem -H tcp://93.175.13.200:2376 $@
