# Generic Python app image for DarkAI lab services.
# Build arg APP_DIR = chatbot (default) | rag-pipeline | mcp-server | vulnerable-sinks | vuln-ml-services

FROM python:3.12-slim

ARG APP_DIR=chatbot
ENV APP_DIR=${APP_DIR}
ENV PYTHONPATH=/workspace/apps/shared
ENV PORT=8000

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

COPY apps/shared /workspace/apps/shared
COPY apps/${APP_DIR}/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt

RUN groupadd -g 1000 darkai \
    && useradd -m -u 1000 -g 1000 -s /bin/bash darkai \
    && mkdir -p /workspace/apps /var/lib/darkai \
    && chown -R 1000:1000 /workspace /var/lib/darkai

USER 1000:1000
WORKDIR /workspace/apps/${APP_DIR}

CMD ["python", "app.py"]
