# Phase 05 — Conteneurisation (Docker & Compose) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Vérification rapide

```bash
docker version
docker compose version
docker run --rm hello-world
```

## Code du corrigé

### Structure cible

```text
05-docker-conteneurisation/
├── .dockerignore
├── Dockerfile
├── requirements.txt
├── docker-compose.yml
├── nginx/
│   └── default.conf
├── data/
│   └── routers.yaml
└── app/
    └── main.py
```

### requirements.txt

```text
fastapi==0.115.6
uvicorn==0.34.0
pyyaml==6.0.2
```

### app/main.py

```python
from __future__ import annotations

import os
from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException

app = FastAPI(title="NetOps Router Inventory API", version="0.1.0")
INVENTORY_PATH = Path(os.getenv("INVENTORY_PATH", "/app/data/routers.yaml"))


def load_routers() -> list[dict]:
    with INVENTORY_PATH.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data.get("routers", [])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/routers")
def list_routers() -> list[dict]:
    return load_routers()


@app.get("/routers/{hostname}")
def get_router(hostname: str) -> dict:
    for router in load_routers():
        if router["hostname"].lower() == hostname.lower():
            return router
    raise HTTPException(status_code=404, detail=f"Router '{hostname}' not found")
```

### Dockerfile

```dockerfile
# --- Stage 1 : builder (installe les dépendances) ---
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1

WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip &&     pip install --no-cache-dir -r requirements.txt

# --- Stage 2 : runtime (image finale minimale et non-root) ---
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1     PATH="/opt/venv/bin:$PATH"     INVENTORY_PATH="/app/data/routers.yaml"

# Créer un utilisateur non-privilégié (sécurité DevSecOps)
RUN groupadd -r appgroup && useradd -r -g appgroup -u 10001 appuser

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY app/ ./app/
COPY data/ ./data/

RUN chown -R appuser:appgroup /app
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### .dockerignore

```text
.venv/
__pycache__/
*.pyc
.git/
*.md
output/
```

### nginx/default.conf

```nginx
server {
    listen 80;
    server_name localhost;

    location / {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### docker-compose.yml

```yaml
services:
  api:
    build: .
    image: netops-api:0.1.0
    environment:
      - INVENTORY_PATH=/app/data/routers.yaml
    networks:
      - netops-net
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
      interval: 15s
      timeout: 3s
      retries: 3

  nginx:
    image: nginx:1.27-alpine
    ports:
      - "8080:80"
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      api:
        condition: service_healthy
    networks:
      - netops-net

networks:
  netops-net:
    driver: bridge
```
