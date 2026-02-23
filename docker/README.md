## Deploy

0. Сгенерить сертификаты: `gen_ca_cert.sh`, `gen_server_cert.sh`, `gen_client_cert.sh`.

1. Положить сертификаты на машинку, где будет крутиться докер:

`/etc/docker/ssl`:

- ca.pem
- server-key.pem
- server-cert.pem

2. Запустить `setup.sh` (на сервере).

## Use

Для работы нужно положить клиентские сертификаты в [certs/client](certs/client).

- Исполнить произвольную docker-команду: `./remote_docker.sh version`.
- Запушить образ таски: `./build_and_push_task.sh <category>/<task_name>`.
