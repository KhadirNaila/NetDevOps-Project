# Phase 03 — Culture & principes DevOps

- **Durée indicative** : 1 à 2 jours (lecture, analyse et discussion en binôme)
- **Objectif** : acquérir le *mindset* et le vocabulaire essentiels qui expliquent **pourquoi** les outils des phases suivantes (Ansible, Docker, Terraform, Kubernetes, CI/CD, GitOps) sont conçus ainsi.

## Prérequis & outils

- Aucun outil supplémentaire nécessaire (un papier/tableau blanc ou un fichier Markdown pour schématiser).

## Concepts théoriques à comprendre

### 1. Impératif vs Déclaratif
- **Impératif** (*comment*) : lister une suite d'étapes (« crée un utilisateur, puis si le dossier n'existe pas crée-le, puis ajoute telle ligne »). Ex. script Bash classique, commandes CLI réseau manuelles.
- **Déclaratif** (*quoi*) : décrire l'état final souhaité (« je veux 3 conteneurs et ce peering BGP actif »). L'outil calcule lui-même ce qu'il faut faire pour y arriver. Ex. Terraform, Kubernetes, ArgoCD.

### 2. Idempotence
- Une opération est **idempotente** si l'appliquer 1 fois ou 10 fois produit **exactement le même résultat**, sans effets de bord (pas de doublons, pas d'erreur fatale au 2e passage).
- *Contre-exemple* : `echo "route ..." >> config.cfg` ajoute la ligne en double à chaque exécution.
- *Bon exemple* : Ansible vérifie l'état actuel et ne modifie que ce qui diffère (`changed=0` au 2e run).

### 3. Infrastructure mutable vs immuable (Pets vs Cattle)
- **Mutable (*Pets*)** : on maintient, patche et répare un serveur ou un équipement sur la durée. Risque élevé de divergence (*snowflake server*).
- **Immuable (*Cattle*)** : on ne modifie jamais un artefact/conteneur en production à la main. On construit une **nouvelle image**, on la teste, on remplace l'ancienne et on la détruit.

### 4. Configuration drift (dérive de configuration)
- Écart progressif entre la configuration documentée (dans Git) et l'état réel en production (à cause de modifications manuelles en urgence non reportées).

### 5. Shift-Left & boucles de feedback courtes
- Détecter les erreurs de syntaxe, bugs, régressions ou failles de sécurité **le plus tôt possible** (à la PR ou en local) plutôt qu'en production pendant une fenêtre de maintenance.
- Privilégier des changements **petits et fréquents** plutôt que de gros déploiements risqués une fois par trimestre.

## Cas d'usage concrets (lien réseau / télécoms)

- Remplacer les *runbooks* manuels en copier-coller SSH par des changements versionnés, reproductibles et testables avant un *change window*.
- Comparer un routeur physique (souvent mutable, mais dont la config doit rester gérée de façon déclarative/idempotente) à un **CNF 5G Core** (AMF/SMF/UPF en conteneurs immuables que l'on remplace par nouvelle version).

## Mini-TP (atelier d'analyse à deux)

1. **Audit de votre code de la Phase 01** :
   - Lister ce qui relève de l'*impératif* vs du *déclaratif*.
   - Identifier au moins 2 risques de non-idempotence ou de *drift* si vous l'utilisiez en production.
2. **Exercice de pensée impératif → déclaratif** :
   - Prendre une tâche réseau simple (ex. configurer une loopback + un voisin BGP sur 3 routeurs) et rédiger côte à côte :
     - la version impérative (suite de commandes CLI),
     - la description déclarative (YAML de l'état cible souhaité).
3. **Schéma du cycle DevOps** :
   - Rédiger un fichier `notes.md` dans ce dossier décrivant le flux complet que vous allez construire dans les phases 04 à 13 : *Code (YAML/Python) → Git → Tests/CI → Build Docker → Déploiement K8s/GitOps → Observabilité → Sécurité → SRE*.

## Checklist de validation

- [ ] Nous savons expliquer concrètement *impératif vs déclaratif* avec un exemple réseau.
- [ ] Nous comprenons ce qu'est l'*idempotence* et savons repérer une commande non idempotente.
- [ ] Nous savons expliquer *mutable vs immuable* et le *configuration drift*.
- [ ] Nous comprenons l'intérêt du *shift-left* et des déploiements petits et fréquents.
- [ ] Le fichier `notes.md` avec le schéma du projet fil rouge est commité dans Git.
