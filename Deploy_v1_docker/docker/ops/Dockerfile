# darkai-ops — Praxis + JupyterLab (LAB-13) for technique reference notebooks

# Praxis v3.0.0 requires Node.js >=24.15.0 (Node 18/20/22 are unsupported).
FROM node:24-bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates curl git bash procps python3 python3-pip python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Module2 notebook stack (LAB-13)
RUN pip3 install --no-cache-dir --break-system-packages \
        jupyterlab==4.2.5 \
        scikit-learn==1.5.2 \
        pandas==2.2.3 \
        numpy==2.1.2 \
        matplotlib==3.9.2

COPY tools/praxis/package.json tools/praxis/package-lock.json* /opt/praxis/
COPY tools/praxis/cli /opt/praxis/cli
# Runtime resource directories referenced by the CLI (init.js reads configs/,
# checklist.js reads checklists/, etc.). Without these, `praxis project init`
# and `praxis checklist` crash with ENOENT inside the container.
COPY tools/praxis/configs /opt/praxis/configs
COPY tools/praxis/checklists /opt/praxis/checklists
COPY tools/praxis/snippets /opt/praxis/snippets
COPY tools/praxis/ai-defense /opt/praxis/ai-defense
COPY tools/praxis/skills /opt/praxis/skills
RUN cd /opt/praxis \
    && npm install --omit=dev --no-audit --no-fund \
    && rm -rf ~/.npm

COPY Deploy_v1_docker/docker/ops/praxis-wrapper.sh /usr/local/bin/praxis
RUN chmod 0755 /usr/local/bin/praxis

RUN if ! getent group 1000 >/dev/null; then groupadd -g 1000 darkai; fi \
    && if ! getent passwd 1000 >/dev/null; then useradd -m -u 1000 -g 1000 -s /bin/bash darkai; fi \
    # The repo is bind-mounted from the host (different uid on Windows Docker
    # Desktop); mark the mount safe so GitHistoryScanner's git calls work
    # (Praxis v3.0.0 fails the scan closed when an agent cannot run git).
    && git config --system --add safe.directory /workspace \
    && mkdir -p /workspace /var/lib/darkai /workspace/phases/p0/notebooks \
    && chown -R 1000:1000 /opt/praxis /var/lib/darkai /workspace \
    # Debian ships python3 only; the lab docs invoke `python` inside darkai-ops
    && ln -sf /usr/bin/python3 /usr/local/bin/python

WORKDIR /workspace
USER 1000:1000
CMD ["sleep", "infinity"]
