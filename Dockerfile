# KNL: Python và một thư viện ngoài (pypdf, để đọc file PDF).
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY scripts/ scripts/
COPY demo/index.html demo/privacy.html demo/ai-shared.js demo/
ENV PYTHONUNBUFFERED=1 HOST=0.0.0.0 PORT=8000 KNL_DATA_DIR=/data TRUST_PROXY=1 COOKIE_SECURE=1
RUN useradd -r -u 10001 knl && mkdir /data && chown knl /data
USER knl
VOLUME /data
EXPOSE 8000
CMD ["python3", "-I", "-u", "scripts/server.py"]
