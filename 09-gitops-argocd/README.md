# Phase 09 — GitOps (ArgoCD)

- **Durée indicative** : 4 à 5 jours
- **Objectif** : faire de Git l'unique source de vérité du déploiement Kubernetes grâce à un contrôleur qui synchronise en continu le cluster avec le dépôt.

## Prérequis & outils

- Cluster **kind** fonctionnel (Phase 07).
- Dépôt Git contenant vos manifests Kubernetes (ou chart Helm) de `netops-api`.
- *(Optionnel)* CLI `argocd` installée dans WSL2.

## Concepts théoriques à comprendre

### 1. Push-based (CI classique) vs Pull-based (GitOps)
- **Push** : le pipeline CI possède des droits d'admin sur le cluster et exécute `kubectl apply`. Problème : secrets sensibles dans la CI, pas de détection si quelqu'un modifie le cluster à la main après coup.
- **Pull (GitOps)** : un agent (**ArgoCD** ou **Flux**) tourne *à l'intérieur* du cluster, surveille le dépôt Git et applique lui-même les écarts.

### 2. Les 4 principes GitOps (OpenGitOps)
1. **Déclaratif** : tout le système est décrit de manière déclarative (manifests K8s/Helm).
2. **Versionné et immuable** : stocké dans Git.
3. **Tiré automatiquement** : l'agent récupère l'état désiré depuis Git.
4. **Réconcilié en continu** : dès que l'état réel diverge (*OutOfSync*), l'agent alerte ou corrige automatiquement (*self-heal*).

### 3. Notions clés ArgoCD
- `Application` (CRD pointant vers un repo Git, une branche/tag, un chemin et un cluster/namespace cible).
- Statuts : `Synced` / `OutOfSync`, `Healthy` / `Degraded` / `Progressing`.
- Politiques de synchro : `automated`, `prune` (supprimer les ressources retirées de Git), `selfHeal` (écraser toute modif manuelle).

## Cas d'usage concrets (lien réseau / télécoms)

- Gérer plusieurs clusters edge/cœur **5G** de façon uniforme et auditable à partir d'un seul dépôt Git.
- Rollback immédiat en production via un simple `git revert`.
- Éliminer le *configuration drift* dans Kubernetes.

## Mini-TP

1. Installer **ArgoCD** dans votre cluster `kind` (dans le namespace `argocd`) en suivant le guide officiel.
2. Accéder à l'interface web d'ArgoCD en local via `kubectl port-forward svc/argocd-server -n argocd 8443:443` et récupérer le mot de passe admin initial.
3. Créer un dossier `k8s/` (ou un dépôt dédié) contenant les manifests de `netops-api` (utilisant l'image publiée sur `ghcr.io` en Phase 08, ou une image locale chargée dans `kind`).
4. Déclarer une `Application` ArgoCD pointant vers ce dossier avec `automated`, `selfHeal: true` et `prune: true`.
5. **Tester le flux GitOps** :
   - Modifier `replicas: 3` → `replicas: 4` dans Git, commiter/merger.
   - Observer ArgoCD détecter le changement et passer automatiquement à 4 pods.
6. **Tester le self-heal** :
   - Modifier manuellement le cluster : `kubectl scale deployment netops-api --replicas=1`.
   - Observer ArgoCD détecter la dérive (*OutOfSync*) et ramener automatiquement le deployment à 4 replicas.
7. **Tester le rollback** :
   - Faire un `git revert` du changement de replicas et vérifier le retour propre à 3 pods.

## Checklist de validation

- [ ] Je sais expliquer la différence entre déploiement *push-based* et *pull-based* (GitOps).
- [ ] ArgoCD tourne dans mon cluster `kind` et affiche mon application `Synced` et `Healthy`.
- [ ] Une modification mergée dans Git est automatiquement appliquée dans le cluster.
- [ ] Une modification manuelle via `kubectl` est automatiquement annulée par le *self-heal*.
- [ ] Un rollback via `git revert` fonctionne proprement.

## Ressources officielles

- Documentation ArgoCD : https://argo-cd.readthedocs.io/
- Principes OpenGitOps : https://opengitops.dev/
