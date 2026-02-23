FROM ctfd/ctfd:3.8.2

USER root

RUN apt-get update && \
    apt-get install -y --no-install-recommends git ca-certificates && \
    rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/notdenied/CTFd-Docker-X.git /tmp/docker_challenges

RUN pip install --no-cache-dir -r /tmp/docker_challenges/docker_challenges/requirements.txt

RUN mv /tmp/docker_challenges/docker_challenges /opt/CTFd/CTFd/plugins/docker_challenges && rm -rf /tmp/docker_challenges

RUN chown -R 1000:1000 /opt/CTFd/CTFd/plugins/docker_challenges

USER 1000
