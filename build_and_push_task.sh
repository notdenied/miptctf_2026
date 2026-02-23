IFS='/' read -r -a arr <<< $1
(./remote_docker.sh image rm ${arr[0]}_${arr[1]} || true)
./remote_docker.sh build -t ${arr[0]}_${arr[1]} ./tasks/${arr[0]}/${arr[1]}/source
