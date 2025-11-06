FROM python:3.11-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


COPY app.py .
COPY config.py .
COPY accounts ./accounts
COPY songs ./songs
COPY playlists ./playlists
COPY templates ./templates
Copy static ./static

CMD ["python", "app.py"]