# Phase 08 — CI/CD (GitHub Actions)

- **Durée indicative** : 1 semaine
- **Objectif** : automatiser les vérifications qualité, les tests, le build et la publication d'images à chaque push / Pull Request, sans effort manuel.

## Prérequis & outils

- Dépôt GitHub partagé (GitHub Actions est gratuit pour les dépôts publics et inclut un quota généreux pour les dépôts privés — **zéro charge sur votre PC**).
- *(Optionnel pour valider en local)* `ruff`, `yamllint`, `pytest` dans votre `venv` Python.

## Concepts théoriques à comprendre

### 1. CI vs CD
- **CI (Continuous Integration)** : à chaque modification, vérifier automatiquement la syntaxe (*lint*), exécuter les tests unitaires, construire l'artefact/image.
- **CD (Continuous Delivery)** : garder l'artefact toujours prêt à être déployé (validation manuelle optionnelle).
- **CD (Continuous Deployment)** : déployer automatiquement en environnement cible quand tous les tests passent.

### 2. Anatomie d'un pipeline (GitHub Actions)
- Fichier YAML dans `.github/workflows/*.yml`.
- **Triggers (`on:`)** : `push`, `pull_request`, `workflow_dispatch`, `schedule` (cron).
- **Jobs & Runners** : machines virtuelles éphémères (`ubuntu-latest`) qui exécutent vos étapes.
- **Steps & Actions** : étapes séquentielles, actions réutilisables (`actions/checkout`, `docker/build-push-action`).
- **Artifacts & Cache** : partager des fichiers entre jobs et accélérer les builds.
- **Secrets & Permissions** : ne jamais coder de token en dur ; utiliser GitHub Secrets / `GITHUB_TOKEN` (principe du moindre privilège).

## Cas d'usage concrets (lien réseau / télécoms)

- **CI réseau** : valider automatiquement la syntaxe YAML, les templates Jinja2 et les règles BGP/OSPF (ex. avec `pytest`, **Containerlab** ou **Batfish**) avant toute mise en production.
- Empêcher qu'une PR cassée soit mergée dans `main`.
- Builder et publier automatiquement vos images Docker versionnées sur un registre (`ghcr.io`).

## Mini-TP

1. Écrire au moins 2–3 tests unitaires avec **`pytest`** pour votre projet `netops-api` / générateur de configs (ex. `/health` retourne 200, `/routers` contient des routeurs valides, aucune loopback dupliquée).
2. Créer `.github/workflows/ci.yml` qui se déclenche sur chaque `pull_request` vers `main` et chaque `push` sur `main` :
   - **Job 1 (`lint-and-test`)** :
     - checkout du code
     - setup Python 3.12
     - `ruff check .` (lint Python)
     - `yamllint .` (lint YAML)
     - `pytest`
   - **Job 2 (`build-and-push`)** (exécuté uniquement si `lint-and-test` réussit et sur push vers `main`) :
     - login sur GitHub Container Registry (`ghcr.io`) via `GITHUB_TOKEN`
     - build et push de l'image Docker taguée avec le SHA du commit (`ghcr.io/<org>/netops-api:<sha>`) et `latest`.
3. **Vérifier le rôle de garde-fou** :
   - Ouvrir une PR contenant volontairement une erreur de syntaxe YAML ou un test qui échoue.
   - Constater que le check passe au rouge et bloque le merge.
   - Corriger l'erreur, pousser, voir passer au vert, puis merger et vérifier l'image publiée dans l'onglet *Packages* de GitHub.

## Checklist de validation

- [ ] Je sais expliquer la différence entre CI, Continuous Delivery et Continuous Deployment.
- [ ] Un workflow GitHub Actions tourne automatiquement à chaque PR et chaque push sur `main`.
- [ ] Le pipeline exécute du linting, des tests `pytest`, puis un build/push Docker sur `ghcr.io`.
- [ ] Un push volontairement cassé a bien fait échouer le pipeline.
- [ ] Aucun secret ni token n'est présent en clair dans le dépôt.

## Ressources officielles

- Documentation GitHub Actions : https://docs.github.com/actions
- Documentation `pytest` : https://docs.pytest.org/
- Documentation `ruff` : https://docs.astral.sh/ruff/
