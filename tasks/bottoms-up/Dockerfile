FROM ubuntu@sha256:fdb6c9ceb1293dcb0b7eda5df195b15303b01857d7b10f98489e7691d20aa2a1 AS ubuntu

FROM pwn.red/jail

COPY --from=ubuntu / /srv

RUN mkdir -p /srv/app
COPY flag.txt /srv/app/flag.txt
COPY --chmod=555 chall /srv/app/chall
COPY --chmod=555 run.sh /srv/app/run
