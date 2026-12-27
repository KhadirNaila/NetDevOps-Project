# Roadmap DevOps pour Ingénieurs Réseaux

Parcours progressif **NetDevOps** conçu pour deux ingénieurs réseaux (Master réseau, cœur 4G/5G, MPLS/IP, BGP, IS-IS) souhaitant passer de l'ingénierie réseau classique aux pratiques DevOps et Cloud-Native modernes.

## Environnement recommandé

Votre machine (**Intel i5-13400F, 32 Go DDR4, Windows + WSL2**) permet de tout exécuter localement sans coût cloud jusqu'à la Phase 10.

- **OS** : Windows + **WSL2 (Ubuntu 24.04)**
- **Éditeur** : VS Code avec l'extension *Remote - WSL*
- **Outils de base** : Git, Python 3 (`venv`, `pip`), Docker Engine (ou Docker Desktop intégré à WSL2)
- **Collaboration** : Un dépôt GitHub (ou GitLab) partagé en binôme

## Fil rouge

Vous allez faire évoluer **le même mini-projet** tout au long du parcours : un outil d'inventaire et de génération/déploiement de configurations réseau (ex. peering **BGP** / loopbacks sur des routeurs **FRR**). À la fin de la Phase 13, vous disposerez d'un projet portfolio **NetDevOps** complet de bout en bout.

## Sommaire des phases

| # | Phase | Durée indicative | Statut |
|---|-------|------------------|--------|
| 01 | [Python pour l'automatisation (API REST, JSON/YAML, Jinja2)](./01-python-api-templates/README.md) | 3–5 jours | [ ] |
| 02 | [Git & travail collaboratif](./02-git-collaboratif/README.md) | 2–4 jours | [ ] |
| 03 | [Culture & principes DevOps](./03-culture-principes-devops/README.md) | 1–2 jours | [ ] |
| 04 | [Automatisation & gestion de configuration (Ansible)](./04-ansible-automatisation/README.md) | 1 semaine | [ ] |
| 05 | [Conteneurisation (Docker)](./05-docker-conteneurisation/README.md) | 1 semaine | [ ] |
| 06 | [Infrastructure as Code (Terraform / OpenTofu)](./06-terraform-iac/README.md) | 1 semaine | [ ] |
| 07 | [Orchestration de conteneurs (Kubernetes)](./07-kubernetes-orchestration/README.md) | 2–3 semaines | [ ] |
| 08 | [CI/CD (GitHub Actions)](./08-cicd-github-actions/README.md) | 1 semaine | [ ] |
| 09 | [GitOps (ArgoCD)](./09-gitops-argocd/README.md) | 4–5 jours | [ ] |
| 10 | [Cloud (AWS SAA — réservé pour la suite)](./10-cloud-aws-saa/README.md) | À planifier | [ ] |
| 11 | [Observabilité & Télémétrie](./11-observabilite-telemetrie/README.md) | 1 semaine | [ ] |
| 12 | [DevSecOps](./12-devsecops/README.md) | 4–5 jours | [ ] |
| 13 | [Fiabilité & Pratiques SRE](./13-sre-fiabilite/README.md) | 3–5 jours | [ ] |

## Conseils pour travailler en binôme

- Utilisez ce dépôt pour ranger vos TP dans chaque dossier correspondant.
- Dès la Phase 02, appliquez la règle : **aucun push direct sur `main`**, chaque changement passe par une branche et une Pull Request relue par l'autre.
- Avant chaque TP, vérifiez l'état mémoire dans WSL2 si besoin (`free -h`) ; ne laissez pas tourner les stacks inutilisées en même temps si vous ouvrez plusieurs clusters.
