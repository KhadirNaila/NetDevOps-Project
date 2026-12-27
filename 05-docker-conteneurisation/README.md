# Phase 05 — Conteneurisation (Docker)

- **Durée indicative** : 1 semaine
- **Objectif** : packager une application avec toutes ses dépendances dans une image portable, légère et reproductible, et comprendre le réseau des conteneurs sous Linux.

## Prérequis & outils

- Docker Engine installé dans WSL2 (ou Docker Desktop avec intégration WSL2 activée).
- Vérifier le bon fonctionnement :
  ```bash
  docker version
  docker compose version
  docker run --rm hello-world
  ```

## Concepts théoriques à comprendre

### 1. Conteneur vs Machine Virtuelle
- Une **VM** virtualise le matériel et embarque un noyau complet (OS invité).
- Un **conteneur** est un processus Linux isolé qui partage le **noyau de l'hôte**, via :
  - **Namespaces** : isolation de vue (PID, réseau `net`, mount, UTS, user).
  - **Cgroups** : limitation de ressources (CPU, RAM, I/O).

### 2. Images, couches & Dockerfile
- Standard **OCI** : une image est une pile de couches (*layers*) en lecture seule (cache de build).
- Instructions clés : `FROM`, `WORKDIR`, `COPY`, `RUN`, `ENV`, `EXPOSE`, `USER`, `CMD` / `ENTRYPOINT`.
- **Multi-stage build** : compiler/préparer dans une image lourde, copier uniquement l'artefact final dans une image minimale (`slim` ou `alpine`).
- **`.dockerignore`** : exclure `.venv`, `.git`, fichiers temporaires.
- Bonnes pratiques : tag de version précis (éviter `latest` en prod), utilisateur non-root.

### 3. Persistance & Réseau Docker
- **Volumes** (gérés par Docker) vs **Bind mounts** (dossier hôte monté).
- Drivers réseau : `bridge` (défaut, réseau privé interne + NAT), `host`, `macvlan` (IP directe sur le LAN), `overlay` (multi-hôtes).
- **DNS interne** sur un réseau bridge personnalisé : les conteneurs se joignent par leur **nom de service**.

### 4. Docker Compose
- Décrire une pile multi-conteneurs dans un fichier YAML (`docker-compose.yml`) : services, réseaux, volumes, variables d'environnement, dépendances (`depends_on` + `healthcheck`).

## Cas d'usage concrets (lien réseau / télécoms)

- Packager votre outil d'inventaire/API réseau pour qu'il fonctionne à l'identique sur vos deux PC, en CI et sur un serveur.
- Faire tourner des nœuds réseau légers (FRR, Nokia SR Linux, Open5GS, Prometheus, Grafana) en quelques secondes — base de Containerlab et des **CNF 5G**.

## Mini-TP

1. Créer une petite API Python avec **FastAPI** (ex. `app/main.py`) qui lit votre fichier `routers.yaml` et expose :
   - `GET /health` → `{"status": "ok"}`
   - `GET /routers` → la liste des routeurs
   - `GET /routers/{hostname}` → les infos d'un routeur précis (404 s'il n'existe pas)
2. Écrire un `Dockerfile` **multi-stage** utilisant `python:3.12-slim` et exécutant l'app sous un **utilisateur non-root**.
3. Créer un `.dockerignore`, builder l'image (`docker build -t netops-api:0.1.0 .`), et comparer la taille avec une image non optimisée.
4. Écrire un `docker-compose.yml` qui lance :
   - `api` (votre API FastAPI)
   - `nginx` (reverse proxy qui redirige `/` vers `http://api:8000`)
   - sur un réseau Docker `bridge` personnalisé (`netops-net`).
5. **Exploration réseau (votre point fort)** :
   - Lancer `docker compose up -d`.
   - Inspecter le réseau (`docker network inspect ...`), les interfaces `veth` sur l'hôte (`ip link`), et le routage/NAT (`ip addr`, `iptables` ou `nftables`) pour faire le lien concret avec ce que vous connaissez en réseau Linux.
6. Tester les endpoints via `curl http://localhost:8080/routers`, puis tout nettoyer proprement avec `docker compose down`.

## Checklist de validation

- [ ] Je sais expliquer la différence entre une VM et un conteneur (namespaces + cgroups).
- [ ] Mon `Dockerfile` est multi-stage, utilise un tag précis et tourne en utilisateur non-root.
- [ ] Mon `docker-compose.yml` connecte l'API et Nginx par nom de service DNS sur un réseau bridge dédié.
- [ ] J'ai observé les interfaces `veth`/bridge créées par Docker sur WSL2.
- [ ] L'image builde proprement sur les deux PC et les fichiers sont commités via PR.

## Ressources officielles

- Documentation Docker : https://docs.docker.com/
- Documentation FastAPI : https://fastapi.tiangolo.com/
