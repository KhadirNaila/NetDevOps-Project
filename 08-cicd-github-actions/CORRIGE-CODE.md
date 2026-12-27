# Phase 08 — CI/CD (GitHub Actions) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Code du corrigé

### 05-docker-conteneurisation/tests/test_api.py

```python
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_list_routers_unique_hostnames() -> None:
    resp = client.get("/routers")
    assert resp.status_code == 200
    routers = resp.json()
    assert len(routers) > 0
    hostnames = [r["hostname"] for r in routers]
    assert len(hostnames) == len(set(hostnames)), "Hostnames dupliqués !"


def test_unknown_router_returns_404() -> None:
    resp = client.get("/routers/DOES-NOT-EXIST")
    assert resp.status_code == 404
```

### .github/workflows/ci.yml

```yaml
name: NetOps CI/CD

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  contents: read

env:
  APP_DIR: 05-docker-conteneurisation
  IMAGE_NAME: ghcr.io/${{ github.repository_owner }}/netops-api

jobs:
  lint-and-test:
    name: Lint & Pytest
    runs-on: ubuntu-latest

    steps:
      - name: Recuperer le code
        uses: actions/checkout@v4

      - name: Installer Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip

      - name: Installer les dependances + outils QA
        run: |
          python -m pip install --upgrade pip
          pip install -r ${{ env.APP_DIR }}/requirements.txt httpx pytest ruff yamllint

      - name: Lint Python (ruff)
        run: ruff check ${{ env.APP_DIR }}/

      - name: Lint YAML (yamllint)
        run: yamllint -d relaxed ${{ env.APP_DIR }}/data/

      - name: Executer les tests unitaires
        working-directory: ${{ env.APP_DIR }}
        env:
          INVENTORY_PATH: data/routers.yaml
        run: pytest -v

  build-and-push:
    name: Build & Push Docker Image (GHCR)
    needs: lint-and-test
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write

    steps:
      - name: Recuperer le code
        uses: actions/checkout@v4

      - name: Connexion a GitHub Container Registry
        uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Tag image (lowercase)
        id: meta
        run: |
          IMAGE_LOWER=$(echo "${{ env.IMAGE_NAME }}" | tr '[:upper:]' '[:lower:]')
          SHORT_SHA=$(echo "${{ github.sha }}" | cut -c1-7)
          echo "image=${IMAGE_LOWER}" >> "$GITHUB_OUTPUT"
          echo "sha_tag=${SHORT_SHA}" >> "$GITHUB_OUTPUT"

      - name: Build & Push
        uses: docker/build-push-action@v6
        with:
          context: ${{ env.APP_DIR }}
          push: true
          tags: |
            ${{ steps.meta.outputs.image }}:${{ steps.meta.outputs.sha_tag }}
            ${{ steps.meta.outputs.image }}:latest
```
