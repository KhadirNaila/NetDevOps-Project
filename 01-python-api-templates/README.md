# Phase 01 — Python pour l'automatisation (API REST, JSON/YAML, Jinja2)

- **Durée indicative** : 3 à 5 jours
- **Acquis de départ** : Linux, Python orienté objet
- **Objectif** : passer du Python « classique » au Python orienté automatisation réseau et DevOps (consommation d'API, données structurées, génération de configurations).

## Prérequis & outils

Dans WSL2 (Ubuntu) :
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
pip install requests pyyaml jinja2
```

## Concepts théoriques à comprendre

### 1. Sérialisation de données : JSON et YAML
- **JSON** (`json` en stdlib) : format privilégié pour les échanges machine-à-machine (API REST).
- **YAML** (`PyYAML`) : format lisible par l'humain, utilisé partout en DevOps (Ansible, Docker Compose, Kubernetes, GitHub Actions, Terraform/OpenTofu configs annexes).
- Différences clés : indentation stricte en YAML, support des commentaires en YAML (absent en JSON), types (`bool`, `int`, `list`, `dict`), chargement sécurisé (`yaml.safe_load` et non `yaml.load`).

### 2. API REST & HTTP
- Modèle client/serveur sans état (*stateless*).
- **Méthodes HTTP** : `GET` (lire), `POST` (créer), `PUT`/`PATCH` (remplacer/modifier), `DELETE` (supprimer).
- **Codes de statut** : `2xx` (succès), `3xx` (redirection), `4xx` (erreur client : 400, 401, 403, 404, 429), `5xx` (erreur serveur : 500, 502, 503).
- **Headers & authentification** : `Content-Type: application/json`, `Accept`, `Authorization: Bearer <token>`.
- Paramètres d'URL (`query params`) et corps JSON (`payload`).
- Gestion des erreurs réseau, timeouts (`timeout=5`) et `response.raise_for_status()`.

### 3. Templating avec Jinja2
- Principe : séparer **les données** (YAML/JSON/API), **le modèle** (template `.j2`) et **la logique** (script Python).
- Syntaxe essentielle :
  - Variables : `{{ router.hostname }}`
  - Boucles : `{% for neighbor in router.bgp.neighbors %} ... {% endfor %}`
  - Conditions : `{% if neighbor.remote_as != router.bgp.asn %} ... {% endif %}`
  - Filtres : `| upper`, `| default(...)`, `| join(',')`
  - Gestion des espaces blancs : `{%-` et `-%}` pour produire des configs propres.

## Cas d'usage concrets (lien réseau / télécoms)

- Récupérer dynamiquement des préfixes, VLAN ou IP depuis une API IPAM/DCIM (ex. **NetBox**).
- Générer automatiquement 100 configurations de routeurs PE/P (BGP, IS-IS, VRF, MPLS) à partir d'une seule source YAML.
- Interroger un contrôleur SDN ou un équipement via RESTCONF / HTTP API.

## Mini-TP

### Partie A — Consommer une API REST
1. Écrire un script `fetch_api.py` qui appelle `https://jsonplaceholder.typicode.com/users` avec `requests.get(..., timeout=5)`.
2. Vérifier le code HTTP, parser le JSON et afficher proprement pour chaque utilisateur : `id`, `name`, `email`, `company.name`.
3. Gérer proprement le cas d'une URL invalide (404) ou d'un timeout avec `try/except requests.RequestException`.
4. Sauvegarder le résultat filtré dans un fichier `users.json` et un fichier `users.yaml`.

### Partie B — Générer des configs BGP via YAML + Jinja2
1. Créer un fichier `routers.yaml` décrivant au moins 3 routeurs (`R1`, `R2`, `R3`) avec :
   - `hostname`
   - `loopback_ip`
   - `asn`
   - `neighbors` (liste de voisins avec `ip`, `remote_as`, `description`)
2. Créer un template `templates/bgp.j2` qui génère une configuration réseau lisible (style Cisco/FRR) avec boucle sur les voisins et condition (ex. marquer eBGP vs iBGP selon si `remote_as == asn`).
3. Écrire `generate_configs.py` qui lit `routers.yaml`, charge le template Jinja2, et écrit les fichiers générés dans un dossier `output/` (`R1.cfg`, `R2.cfg`, `R3.cfg`).
4. *(Bonus)* Ajouter un test de validation : vérifier avant génération qu'aucune `loopback_ip` n'est dupliquée et que chaque ASN est un entier positif.

## Checklist de validation

- [ ] Je sais convertir un dictionnaire Python en JSON et en YAML (et inversement).
- [ ] Je sais faire un `GET` et un `POST` avec `requests`, gérer les timeouts et codes d'erreur HTTP.
- [ ] J'ai compris pourquoi `yaml.safe_load()` est indispensable.
- [ ] J'ai généré automatiquement les configs de `R1`, `R2`, `R3` à partir d'un seul template Jinja2 et d'un fichier YAML.
- [ ] Je suis capable d'ajouter un 4e routeur uniquement en modifiant `routers.yaml`, sans toucher au code Python.

## Ressources officielles

- Documentation `requests` : https://requests.readthedocs.io/
- Documentation `PyYAML` : https://pyyaml.org/wiki/PyYAMLDocumentation
- Documentation `Jinja2` : https://jinja.palletsprojects.com/
