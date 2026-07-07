# darkai-agents — multi-agent / A2A (P3+)

FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

COPY apps/shared /workspace/apps/shared
COPY apps/multi-agent/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt

RUN groupadd -g 1000 darkai \
    && useradd -m -u 1000 -g 1000 -s /bin/bash darkai \
    && mkdir -p /workspace/apps/multi-agent /var/lib/darkai \
    && chown -R 1000:1000 /workspace /var/lib/darkai

ENV PYTHONPATH=/workspace/apps/shared
WORKDIR /workspace/apps/multi-agent
USER 1000:1000
EXPOSE 8100
CMD ["python", "app.py"]
