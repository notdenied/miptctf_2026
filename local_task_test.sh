IFS='/' read -r -a arr <<< $1
(docker stop mipt_ctf_test_task || true) && (docker rm mipt_ctf_test_task || true)
(docker image rm $1 || true)
docker build -t $1 ./tasks/$1/source
(docker stop mipt_ctf_test_task || true) && (docker rm mipt_ctf_test_task || true)
docker run --name mipt_ctf_test_task -p 3000:443 -p 3001:1337 $1
