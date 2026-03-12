(./remote_docker.sh image rm $1 || true)
./remote_docker.sh build -t $1 ./tasks/$1/source || echo "ERROR building image for task $1, skipping..."
