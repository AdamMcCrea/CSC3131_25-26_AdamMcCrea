# Dependency Stage - installs python dependencies

FROM python:3.11-slim AS dependency
WORKDIR /install

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Content Stage - Copies application code, then runs app
FROM python:3.11-slim AS content
WORKDIR /app
COPY --from=dependency /usr/local/lib/python3.11/site-packages/ /usr/local/lib/python3.11/site-packages/

COPY app.py .
COPY config.py .
COPY accounts ./accounts
COPY songs ./songs
COPY playlists ./playlists
COPY security ./security
COPY templates ./templates
COPY logs ./logs
COPY static ./static

CMD ["python", "app.py"]