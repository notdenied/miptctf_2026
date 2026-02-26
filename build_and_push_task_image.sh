(./remote_docker.sh image rm $1 || true)
./remote_docker.sh build -t $1 ./tasks/$1/source
