FROM python:3.12-slim

WORKDIR /app

# Install dependencies
RUN pip install --no-cache-dir numpy pandas flask flask-cors scikit-learn scipy

# Copy generated artifacts and server code
COPY only_org/black_box.pkl only_org/black_box_core.pyc ./
COPY only_org/ctf_server.py .

# Setup uploads directory
RUN mkdir -p uploads

ENV FLAG="MIPT{hunter_aboba_brut_sosiski_y5g16_t}"

EXPOSE 5000

# Start the server
CMD ["python", "ctf_server.py"]
