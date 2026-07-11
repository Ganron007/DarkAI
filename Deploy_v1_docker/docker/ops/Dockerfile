# darkai-ops — Praxis + JupyterLab (LAB-13) for COAE notebooks

FROM node:20-bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates curl git bash procps python3 python3-pip python3-venv \
    && rm -rf /var/lib/apt/lists/*

# COAE Mod2 notebook stack (LAB-13)
RUN pip3 install --no-cache-dir --break-system-packages \
        jupyterlab==4.2.5 \
        scikit-learn==1.5.2 \
        pandas==2.2.3 \
        numpy==2.1.2 \
        matplotlib==3.9.2

COPY tools/praxis/package.json tools/praxis/package-lock.json* /opt/praxis/
COPY tools/praxis/cli /opt/praxis/cli
RUN cd /opt/praxis \
    && npm install --omit=dev --no-audit --no-fund \
    && rm -rf ~/.npm

COPY Deploy_v1_docker/docker/ops/praxis-wrapper.sh /usr/local/bin/praxis
RUN chmod 0755 /usr/local/bin/praxis

RUN if ! getent group 1000 >/dev/null; then groupadd -g 1000 darkai; fi \
    && if ! getent passwd 1000 >/dev/null; then useradd -m -u 1000 -g 1000 -s /bin/bash darkai; fi \
    && mkdir -p /workspace /var/lib/darkai /workspace/phases/p0/notebooks \
    && chown -R 1000:1000 /opt/praxis /var/lib/darkai /workspace

WORKDIR /workspace
USER 1000:1000
CMD ["sleep", "infinity"]
