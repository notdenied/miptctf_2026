FROM ubuntu:24.04 AS build

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc6-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY readflag.c /build/readflag.c
RUN gcc -O2 -s -o /build/readflag /build/readflag.c

FROM ubuntu@sha256:fdb6c9ceb1293dcb0b7eda5df195b15303b01857d7b10f98489e7691d20aa2a1 AS ubuntu

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    && rm -rf /var/lib/apt/lists/*

FROM pwn.red/jail

COPY --from=ubuntu / /srv

RUN mkdir -p /srv/app
COPY --chmod=555 js /srv/app/js
COPY --chmod=555 entrypoint.py /srv/app/run

COPY flag.txt /srv/app/flag.txt
COPY --from=build /build/readflag /srv/app/readflag
RUN chown root:root /srv/app/readflag /srv/app/flag.txt && \
    chmod 4755 /srv/app/readflag && \
    chmod 0400 /srv/app/flag.txt
