Build ctfd image:
`docker build -t ctfd-with-docker-plugin .`

When you can setup the board:
`docker compose up -d`

Fix permissions for uploads/logs:

```bash
docker volume ls
docker volume inspect board_uploads
chown -R 1000:1000 /var/lib/docker/volumes/board_uploads/_data
```
