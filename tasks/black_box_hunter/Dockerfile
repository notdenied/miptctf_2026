FROM python:3.9-slim

WORKDIR /app

COPY only_org/ ./only_org/
COPY challenge.yml ./

RUN pip install --no-cache-dir numpy pandas flask flask-cors py_compile scikit-learn scipy

WORKDIR /app/only_org
RUN python create_black_box.py && \
    python compile_core.py

WORKDIR /app
RUN mkdir -p /app/build

RUN cp /app/only_org/black_box.pkl /app/build/ && \
    cp /app/only_org/black_box_core.pyc /app/build/

COPY participant/README.md /app/build/ 2>/dev/null

COPY participant/baseline.py /app/build/ 2>/dev/null || echo ""

RUN tar -czf /app/build/source.tar.gz -C /app/build black_box.pkl black_box_core.pyc README.md $(test -f /app/build/baseline.py && echo "baseline.py")

COPY only_org/ctf_server.py /app/ctf_server.py

EXPOSE 5000

RUN mkdir -p /app/uploads

RUN echo '#!/bin/bash\n\
echo "=========================================="\n\
echo "CTF BLACK BOX SERVER"\n\
echo "=========================================="\n\
echo ""\n\
echo " Архив для участников: /app/build/source.tar.gz"\n\
echo "   (отдайте этот файл участникам)"\n\
echo ""\n\
echo " Запуск сервера на порту 5000..."\n\
echo "   Участники будут отправлять решения сюда"\n\
echo ""\n\
python /app/ctf_server.py' > /app/start.sh && chmod +x /app/start.sh

CMD ["/app/start.sh"]