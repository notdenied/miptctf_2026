FROM ubuntu:24.04

RUN apt update && apt-get -y install python3 python3-pip
RUN python3 -m pip config set global.break-system-packages true
RUN pip install --no-cache-dir playwright
RUN playwright install-deps
RUN apt-get clean

ARG APP_USER=app
ARG APP_UID=10001
ARG APP_GID=10001

RUN groupadd --gid ${APP_GID} ${APP_USER} && useradd --uid ${APP_UID} --gid ${APP_GID} ${APP_USER}
RUN mkdir /home/app && chown ${APP_UID}:${APP_GID} /home/app

USER ${APP_UID}:${APP_GID}

RUN playwright install
RUN python3 -m pip config set global.break-system-packages true

EXPOSE 443 1337

ENV FLAG="MIPT{n3w_dnS_f3at4r3s_enj013r_ae8ec3c34bfda82}"
ENV SECRET_KEY="SECRET_KEY{dnsconfusion-secret-y4u-c4nt-predict-it!!}"

WORKDIR /home/app

COPY app.py requirements.txt nginx.conf entrypoint.sh /home/app/
COPY templates/ /home/app/templates/
COPY static/ /home/app/static/

USER root
RUN apt-get update && \
  apt-get install -y nginx openssl dnsutils && \
  rm -rf /var/lib/apt/lists/* && \
  pip install --no-cache-dir -r requirements.txt && \
  mkdir -p /etc/nginx/certs && \
  openssl req -x509 -nodes -newkey rsa:2048 \
  -subj "/CN=localhost" \
  -keyout /etc/nginx/certs/self.key \
  -out /etc/nginx/certs/self.crt \
  -days 365 && \
  mv /home/app/nginx.conf /etc/nginx/nginx.conf

RUN chown -R app:app /etc/nginx/certs

CMD ["/home/app/entrypoint.sh"]
