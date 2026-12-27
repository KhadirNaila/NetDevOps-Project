# Phase 09 — GitOps avec ArgoCD (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Code du corrigé

### Installation ArgoCD (kind)

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Attendre que tous les composants soient prêts
kubectl wait --for=condition=Available deployments --all -n argocd --timeout=180s

# Récupérer le mot de passe initial de l'utilisateur 'admin'
kubectl -n argocd get secret argocd-initial-admin-secret   -o jsonpath="{.data.password}" | base64 -d && echo

# Exposer l'UI localement (laisser tourner dans un terminal dédié)
kubectl port-forward svc/argocd-server -n argocd 8443:443
# -> Ouvrir https://localhost:8443 (accepter le certificat auto-signé du lab)
```

### 09-gitops-argocd/argocd-app.yaml

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: netops-api
  namespace: argocd
spec:
  project: default
  source:
    # Remplacer par l'URL de votre dépôt Git (public ou configuré dans ArgoCD)
    repoURL: https://github.com/<votre-org>/learning-devops.git
    targetRevision: main
    path: 07-kubernetes-orchestration/k8s
  destination:
    server: https://kubernetes.default.svc
    namespace: netops
  syncPolicy:
    automated:
      prune: true       # supprime du cluster ce qui est retiré de Git
      selfHeal: true    # annule automatiquement les modifs manuelles kubectl
    syncOptions:
      - CreateNamespace=true
```
