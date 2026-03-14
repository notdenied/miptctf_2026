FROM ubuntu:24.04 AS build

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc6-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY readflag.c /build/readflag.c
RUN gcc -O2 -s -o /build/readflag /build/readflag.c

FROM ubuntu@sha256:fdb6c9ceb1293dcb0b7eda5df195b15303b01857d7b10f98489e7691d20aa2a1

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    socat \
    python3 \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir /app

WORKDIR /app

RUN mkdir -p /srv/app
COPY --chmod=555 js /app/
COPY --chmod=555 entrypoint.py /app/
COPY --from=build /build/readflag /app/
COPY flag.txt /app/

RUN useradd -m -s /bin/bash flag && \
    useradd -m -s /bin/bash pwn

RUN chown flag:flag /app/readflag /app/flag.txt && \
    chown pwn:pwn /app/js /app/entrypoint.py && \
    chmod 4755 /app/readflag && \
    chmod 0400 /app/flag.txt

USER pwn

CMD ["socat","TCP-LISTEN:5000,reuseaddr,fork","EXEC:/app/entrypoint.py"]
