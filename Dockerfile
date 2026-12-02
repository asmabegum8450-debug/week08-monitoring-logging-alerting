FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -u 10001 appuser
COPY app.py .
USER appuser
CMD ["gunicorn","--bind","0.0.0.0:8000","--workers","1","--threads","8","app:app"]
