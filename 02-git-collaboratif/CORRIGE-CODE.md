# Phase 02 — Git & travail collaboratif en binôme (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Configuration Git + SSH (WSL2)

```bash
git config --global user.name "Prenom Nom"
git config --global user.email "email@exemple.com"
git config --global init.defaultBranch main
git config --global pull.rebase false
ssh-keygen -t ed25519 -C "email@exemple.com"
cat ~/.ssh/id_ed25519.pub   # à copier dans GitHub -> Settings -> SSH Keys
ssh -T git@github.com       # vérifier la connexion SSH
```

## Code du corrigé

### .gitignore (à la racine du dépôt)

```gitignore
# Python
.venv/
__pycache__/
*.py[cod]
.pytest_cache/

# Fichiers generes Phase 01
01-python-api-templates/output/
01-python-api-templates/users.json
01-python-api-templates/users.yaml

# Secrets & environnement (NE JAMAIS COMMITER !)
.env
*.pem
*.key
*secret*.dec.*

# Terraform / OpenTofu (Phase 06)
.terraform/
*.tfstate
*.tfstate.*
crash.log

# IDE / OS
.vscode/
.DS_Store
Thumbs.db
```

### Initialisation & clone

```bash
# --- Membre A : initialisation du repo ---
cd /mnt/c/Users/samy-/Desktop/learning_devops
git init
git add .gitignore README.md 01-python-api-templates/
git status   # vérifier qu'aucun .venv/ ni secret n'est stagé !
git commit -m "chore: initial roadmap and phase 01 project"
git remote add origin git@github.com:<votre-org>/learning-devops.git
git push -u origin main

# --- Membre B : clone du dépôt ---
git clone git@github.com:<votre-org>/learning-devops.git
cd learning-devops
```

### Workflow de branche (GitHub Flow)

```bash
# --- Membre A : nouvelle branche + PR ---
git checkout -b feat/add-router-r4
# (édition de 01-python-api-templates/routers.yaml)
git diff                                       # relire ses propres changements
git add 01-python-api-templates/routers.yaml
git commit -m "feat(phase01): add router R4 in AS 65001"
git push -u origin feat/add-router-r4
# -> Ouvrir la PR sur GitHub, attendre la revue de B, puis merger.
```

### Déclencher la mise à jour locale (Membre B)

```bash
# Après le merge de la PR de A dans main :
git checkout fix/r1-asn-b
git fetch origin
git merge origin/main
```

### Marqueurs de conflit Git

```yaml
      - ip: 10.0.0.2
        remote_as: 65001
<<<<<<< HEAD
        description: BACKBONE-R2-iBGP
=======
        description: CORE-R2-iBGP
>>>>>>> origin/main
```

### Clôturer le conflit

```bash
git add 01-python-api-templates/routers.yaml
git commit -m "chore: resolve merge conflict on R1 neighbor description"
git push
```
