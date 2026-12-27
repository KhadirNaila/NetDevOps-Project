# Phase 06 — Infrastructure as Code (Terraform / OpenTofu)

- **Durée indicative** : 1 semaine
- **Objectif** : comprendre le provisioning **déclaratif** d'infrastructure et la gestion d'état (*state*), **100% en local sans compte cloud** (vous appliquerez ces concepts à AWS lors de la Phase 10).

## Prérequis & outils

Dans WSL2 (Ubuntu), installer **OpenTofu** (fork open-source compatible Terraform) ou **Terraform** :
- Docs d'installation : https://opentofu.org/docs/intro/install/ ou https://developer.hashicorp.com/terraform/install
- Vérifier : `tofu version` (ou `terraform version`).
- Docker doit être actif (nous allons utiliser le provider `kreuzwerker/docker`).

## Concepts théoriques à comprendre

### 1. Provisioning vs Configuration
- **Terraform / OpenTofu** : **crée / modifie / détruit** les ressources d'infrastructure (réseaux, VMs, volumes, firewall, load balancers, clusters).
- **Ansible** : **configure** ce qui tourne à l'intérieur des ressources (paquets, fichiers, services, configs réseau).
- Les deux sont complémentaires.

### 2. Langage HCL & blocs essentiels
- `terraform {}` : version requise et *providers* (plugins pour parler à Docker, AWS, Azure, vSphere, Cisco, etc.).
- `resource "<type>" "<nom>" {}` : un objet géré de façon déclarative.
- `variable` / `tfvars` : paramétrer le code sans rien coder en dur.
- `output` : exposer des valeurs calculées (IP, port, URL, ID).
- `data` : lire une ressource existante sans la gérer.
- **Modules** : regrouper des ressources pour les réutiliser (`dev`, `staging`, `prod`).

### 3. Le fichier `state` (`terraform.tfstate`)
- Cartographie exacte entre vos fichiers `.tf` et les ressources réelles créées.
- Critique : **ne jamais le commiter dans Git en clair** (peut contenir des secrets) ; en équipe, on utilise un **remote backend** avec verrouillage (*locking*, ex. S3 + DynamoDB/lockfile en AWS).

### 4. Workflow fondamental
1. `init` : télécharger les providers et initialiser le backend.
2. `plan` : calculer et afficher le diff (ce qui sera créé `+`, modifié `~`, détruit `-`).
3. `apply` : appliquer réellement le plan.
4. `destroy` : supprimer proprement toutes les ressources gérées.

## Cas d'usage concrets (lien réseau / télécoms)

- Déployer des topologies cloud entières (VPC, sous-réseaux, tables de routage, Transit Gateway, Security Groups) en quelques minutes.
- Reproduire à l'identique un environnement de lab, de préprod et de prod sans erreur manuelle.
- Gérer des ressources multi-fournisseurs (cloud + DNS + monitoring + certains équipements réseau via providers dédiés).

## Mini-TP (100% local avec le provider Docker)

1. Créer un dossier `infra/` avec :
   - `versions.tf` (provider `kreuzwerker/docker`)
   - `variables.tf` (`api_port`, `api_image`, `env_name`)
   - `main.tf` qui déclare :
     - un réseau Docker (`docker_network`)
     - un volume (`docker_volume`)
     - votre conteneur `netops-api` de la Phase 05 connecté au réseau et exposant `var.api_port`
   - `outputs.tf` (URL d'accès à l'API, nom du conteneur, ID réseau)
2. Ajouter un `.gitignore` spécifique (`.terraform/`, `*.tfstate`, `*.tfstate.*`, `*.tfvars` sensibles).
3. Exécuter `terraform init`, puis `terraform plan`, puis `terraform apply` (ou `tofu ...`).
4. Vérifier que l'API répond sur le port configuré.
5. **Modifier de façon déclarative** : changer `api_port` via un fichier `dev.tfvars`, lancer `plan` et observer si Terraform modifie sur place (`~`) ou recrée (`-/+`), puis appliquer.
6. **Tester la détection de drift** : supprimer manuellement le conteneur avec `docker rm -f <nom>`, puis relancer `terraform plan` : constater que Terraform détecte l'écart et propose de recréer le conteneur.
7. Nettoyer l'environnement avec `terraform destroy`.

## Checklist de validation

- [ ] Je sais expliquer la différence entre Terraform/OpenTofu et Ansible.
- [ ] Je maîtrise le cycle `init` → `plan` → `apply` → `destroy`.
- [ ] Je sais pourquoi le fichier `state` est critique et ne va pas dans Git.
- [ ] J'ai utilisé `variables`, `outputs` et un fichier `.tfvars`.
- [ ] J'ai observé la détection et la correction d'un *drift* manuel.

## Ressources officielles

- Documentation OpenTofu : https://opentofu.org/docs/
- Documentation Terraform : https://developer.hashicorp.com/terraform/docs
- Provider Docker : https://registry.terraform.io/providers/kreuzwerker/docker/latest/docs
