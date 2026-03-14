FROM python:3.13-slim

ARG APP_USER=app
ARG APP_UID=10001
ARG APP_GID=10001

ENV FLAG="MIPT{w0w_h0w_y0u_3d1t13d_1t?!_4229ab5b3fc867ed273b4c7b9a2448ff}"
ENV SECRET_KEY="SECRET_KEY{you_w1lll_n3v3rr_pr3d1ct_it}"

EXPOSE 15000


WORKDIR /app

COPY app.py requirements.txt /app/
COPY templates/ /app/templates/
COPY static/ /app/static/

RUN pip install --no-cache-dir -r requirements.txt


RUN groupadd --gid ${APP_GID} ${APP_USER} \
  && useradd --uid ${APP_UID} --gid ${APP_GID} --no-create-home --shell /usr/sbin/nologin ${APP_USER} \
  && mkdir -p /app \
  && chown -R ${APP_UID}:${APP_GID} /app

USER ${APP_UID}:${APP_GID}

CMD ["python", "app.py"]
