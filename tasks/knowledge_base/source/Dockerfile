FROM python:3.13-slim

ARG APP_USER=app
ARG APP_UID=10001
ARG APP_GID=10001

ENV FLAG="MIPT{h4h4_s1d3_ch4nnel_l34k_aga1n_b802aa466677bd4}"
ENV CENSOR_URL="http://127.0.0.1:8081"
ENV KB_PORT=8080
ENV CENSOR_PORT=8081

EXPOSE 8080

WORKDIR /app

COPY knowledge_base.py censor.py requirements.txt /app/

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --gid ${APP_GID} ${APP_USER} \
  && useradd --uid ${APP_UID} --gid ${APP_GID} --no-create-home --shell /usr/sbin/nologin ${APP_USER} \
  && mkdir -p /app \
  && chown -R ${APP_UID}:${APP_GID} /app

USER ${APP_UID}:${APP_GID}

CMD sh -c 'python censor.py & python knowledge_base.py & wait'
