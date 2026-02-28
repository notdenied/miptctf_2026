FROM ubuntu:devel@sha256:a61c057b4f69200ecf031519a20db79b8683837ba1dc2a59458d333eb75b174d AS ubuntu

FROM pwn.red/jail

COPY --from=ubuntu / /srv

RUN mkdir -p /srv/app
COPY flag.txt /srv/app/flag.txt
COPY --chmod=555 chall /srv/app/chall
COPY --chmod=555 run.sh /srv/app/run
