IFS='/' read -r -a arr <<< $1
(docker stop mipt_ctf_test_task || true) && (docker rm mipt_ctf_test_task || true)
(docker image rm ${arr[0]}_${arr[1]} || true)
docker build -t ${arr[0]}_${arr[1]} ./tasks/${arr[0]}/${arr[1]}/source
(docker stop mipt_ctf_test_task || true) && (docker rm mipt_ctf_test_task || true)
docker run --name mipt_ctf_test_task -p 4440:4440 ${arr[0]}_${arr[1]}
