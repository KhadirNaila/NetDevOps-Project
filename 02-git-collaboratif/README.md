# Phase 02 — Git & travail collaboratif

- **Durée indicative** : 2 à 4 jours
- **Acquis de départ** : l'un de vous connaît déjà Git ; l'objectif est une maîtrise homogène à deux sur le workflow collaboratif.
- **Objectif** : utiliser Git comme **source unique de vérité** pour votre code, vos scripts et vos configurations d'infrastructure.

## Prérequis & outils

- Git installé dans WSL2 (`git --version`)
- Configuration locale (chacun sur sa machine/session) :
  ```bash
  git config --global user.name "Votre Nom"
  git config --global user.email "votre.email@exemple.com"
  git config --global init.defaultBranch main
  ```
- Authentification SSH vers GitHub (ou GitLab) configurée (`ssh-keygen -t ed25519`).

## Concepts théoriques à comprendre

### 1. Les 4 zones de Git
1. **Working Directory** (fichiers édités)
2. **Staging Area / Index** (`git add`)
3. **Dépôt local** (`git commit`)
4. **Dépôt distant / Remote** (`git push`, `git pull`, `git fetch`)

### 2. Branches & intégration
- **Branches** : travailler en parallèle sans casser `main`.
- **`merge` vs `rebase`** :
  - `merge` préserve l'historique exact et crée un commit de fusion.
  - `rebase` réécrit proprement les commits au-dessus d'une branche (jamais sur une branche publique partagée déjà mergée).
- **`fetch` vs `pull`** : `fetch` récupère sans toucher à vos fichiers ; `pull` = `fetch` + `merge` (ou `rebase`).
- **Annuler proprement** : `git restore`, `git reset` (local), `git revert` (crée un commit inverse, sûr sur une branche partagée).

### 3. Workflow collaboratif (GitHub Flow)
- `main` est protégée : on ne pousse pas directement dessus.
- On crée une branche courte (`feat/add-r4`, `fix/bgp-template`).
- On ouvre une **Pull Request (PR)** / **Merge Request (MR)**.
- Le partenaire relit le diff (*code review*), commente, approuve, puis on merge.
- `.gitignore` : ne jamais versionner `.venv/`, `__pycache__/`, fichiers temporaires ou secrets (`.env`, clés privées).

## Cas d'usage concrets (lien réseau / télécoms)

- Historique complet et auditable de chaque changement BGP/IS-IS (*qui* a changé *quoi*, *quand* et *pourquoi*).
- Rollback instantané d'une erreur de configuration avec `git revert`.
- Relecture systématique par un pair avant une mise en production (*peer review* automatisable).

## Mini-TP (en binôme)

1. Créer un dépôt partagé GitHub/GitLab et y pousser le travail de la **Phase 01** (avec un `.gitignore` propre excluant `.venv/` et `output/`).
2. Activer la protection de branche sur `main` (si disponible sur votre plan) ou s'imposer la règle de passer obligatoirement par PR.
3. **Travail en parallèle** :
   - Membre A crée la branche `feat/add-router-r4` et ajoute `R4` dans `routers.yaml`.
   - Membre B crée la branche `feat/template-description` et ajoute un champ/commentaire dans `bgp.j2`.
   - Chacun ouvre sa PR, relit la PR de l'autre, demande au moins une petite modification, puis merge.
4. **Conflit volontaire** :
   - Les deux modifient la **même ligne** (ex. l'ASN ou la loopback de `R1`) dans deux branches distinctes.
   - Merger la première PR, puis tenter de merger la seconde : observer le conflit, le résoudre en local (`git pull`, édition des marqueurs `<<<<<<<`, `git add`, `git commit`, `git push`).
5. **Test de rollback** :
   - Faire un commit volontairement cassé dans une branche mergée, puis l'annuler proprement avec `git revert <commit-hash>`.

## Checklist de validation

- [ ] Les deux savent expliquer la différence entre `working directory`, `staging`, `local repo` et `remote`.
- [ ] Un `.gitignore` empêche de commiter `.venv/` et des fichiers générés ou sensibles.
- [ ] Chacun a créé une branche, ouvert une PR, effectué une revue de code et mergé.
- [ ] Un conflit de merge a été provoqué puis résolu manuellement sans perte de code.
- [ ] `git log --oneline --graph --all` et `git revert` ont été manipulés.

## Ressources officielles

- Livre *Pro Git* (gratuit en français) : https://git-scm.com/book/fr/v2
- Bac à sable visuel (apprendre les branches) : https://learngitbranching.js.org/
