# Dockerfile for app, copies app to docker image
# Dependency Stage - installs python dependencies

FROM python:3.11-slim AS dependency
WORKDIR /install

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Content Stage - Copies application code and dependencies, then runs app
FROM python:3.11-slim AS content
WORKDIR /app
COPY --from=dependency /usr/local/lib/python3.11/site-packages/ /usr/local/lib/python3.11/site-packages/
COPY --from=dependency /usr/local/bin/ /usr/local/bin/

COPY app.py .
COPY config.py .
COPY accounts ./accounts
COPY songs ./songs
COPY playlists ./playlists
COPY security ./security
COPY templates ./templates
COPY logs ./logs
COPY static ./static

# Running Stage - Running App on gunicorn server
EXPOSE 5000
CMD ["python", "app.py"]
#CMD ["gunicorn", "app:app", "-b", "0.0.0.0:5000", "--workers=2", "--threads=2", "--timeout=120"]