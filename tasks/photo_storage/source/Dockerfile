FROM ubuntu:24.04

RUN apt-get update && \
    apt-get -y install python3 python3-pip libicu-dev python3-icu pkg-config && \
    python3 -m pip config set global.break-system-packages true && \
    pip install --no-cache-dir playwright && \
    playwright install-deps && \
    apt-get clean

ARG APP_USER=app
ARG APP_UID=10001
ARG APP_GID=10001

RUN groupadd --gid ${APP_GID} ${APP_USER} && \
    useradd --uid ${APP_UID} --gid ${APP_GID} ${APP_USER} && \
    mkdir -p /home/app && chown ${APP_UID}:${APP_GID} /home/app

USER ${APP_UID}:${APP_GID}

RUN playwright install chromium
RUN python3 -m pip config set global.break-system-packages true

ENV FLAG="MIPT{p4rs1ng_1s_alw4ys_f4nny}"
ENV SECRET_KEY="SECRET_KEY{jfuocyiuhejwh8ryg7wap9qh8odwcnsivfbuyhps9uon}"

WORKDIR /home/app

COPY requirements.txt /home/app/
USER root
RUN pip install --no-cache-dir -r /home/app/requirements.txt
USER ${APP_UID}:${APP_GID}

COPY app.py /home/app/
COPY templates/ /home/app/templates/
COPY static/ /home/app/static/

EXPOSE 4440

CMD ["python3", "app.py"]
