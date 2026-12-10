FROM node:24-alpine AS frontend
WORKDIR /src
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /srv/fleetflow
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --system -u 10001 fleetflow \
    && mkdir /data && chown fleetflow /data
COPY app ./app
COPY scripts ./scripts
COPY --from=frontend /src/dist ./frontend/dist
RUN chmod -R a+rX app scripts frontend
USER fleetflow
ENV FLEETFLOW_DB=/data/fleetflow.db PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/health', timeout=2)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-proxy-headers"]
