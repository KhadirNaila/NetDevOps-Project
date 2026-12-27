# Phase 07 — Orchestration de conteneurs (Kubernetes)

- **Durée indicative** : 2 à 3 semaines
- **Objectif** : orchestrer vos conteneurs à grande échelle (auto-healing, scaling, rolling updates) et capitaliser sur votre forte maîtrise réseau (CNI, eBPF, BGP, multi-interfaces pour les CNF 5G).

## Prérequis & outils

Dans WSL2 (Ubuntu) — votre PC avec 32 Go de RAM supporte très confortablement un cluster multi-nœuds local (~2 Go utilisés) :
- `kubectl` (CLI Kubernetes)
- `kind` (*Kubernetes in Docker*, pour créer un cluster 1 control-plane + 2 workers)
- `helm` (gestionnaire de packages Kubernetes)

Vérifier :
```bash
kubectl version --client
kind version
helm version
```

## Concepts théoriques à comprendre

### 1. Architecture du cluster
- **Control Plane** : `kube-apiserver` (point d'entrée unique), `etcd` (base clé-valeur contenant l'état du cluster), `kube-scheduler` (place les pods), `kube-controller-manager` (boucles de réconciliation).
- **Worker Nodes** : `kubelet` (agent local), `container runtime` (containerd), `kube-proxy` (règles réseau des Services).

### 2. Objets fondamentaux
- **Namespace** : cloisonnement logique.
- **Pod** : plus petite unité déployable (1 ou plusieurs conteneurs partageant la même IP/network namespace).
- **ReplicaSet / Deployment** : maintient *N* réplicas sains et gère les *rolling updates* / rollbacks.
- **Service** (`ClusterIP`, `NodePort`, `LoadBalancer`) : IP virtuelle stable + répartition de charge devant les pods.
- **Ingress / Gateway API** : routage HTTP(S) L7 entrant.
- **ConfigMap & Secret** : séparer la configuration et les données sensibles de l'image Docker.
- **Probes** : `readinessProbe` (prêt à recevoir du trafic ?) et `livenessProbe` (encore vivant ou à redémarrer ?).
- **Requests & Limits** : CPU/RAM réservés et plafonnés.
- **Helm** : templating et packaging de manifests Kubernetes (équivalent d'un `apt` pour K8s).

### 3. Réseau Kubernetes (votre super-pouvoir !)
- Modèle plat : chaque pod a sa propre IP, sans NAT entre pods.
- **CNI (Container Network Interface)** :
  - **Calico** : routage IP pur + support **BGP** natif vers votre infrastructure core.
  - **Cilium** : dataplane **eBPF** haute performance, observabilité réseau (Hubble), remplacement de kube-proxy.
  - **Multus** *(spécifique telco)* : attacher plusieurs interfaces réseau à un même Pod (séparation signaling / user plane / OAM pour **5GC CNF : AMF, SMF, UPF**), SR-IOV / DPDK.
- **NetworkPolicy** : pare-feu L3/L4 déclaratif entre pods.
- **MetalLB** : fournir des IP `LoadBalancer` sur bare-metal/lab via L2 ou **BGP**.

## Cas d'usage concrets (lien réseau / télécoms)

- **Cœur 5G cloud-native (5GC)** : déploiement et orchestration des fonctions réseau conteneurisées (CNF).
- Haute disponibilité, mises à jour sans coupure et autoscaling d'outils NetOps/OSS/BSS.

## Mini-TP

1. **Créer le cluster local multi-nœuds** :
   - Écrire un fichier `kind-config.yaml` (1 control-plane + 2 workers, optionnellement `disableDefaultCNI: true` si vous installez directement Cilium ou Calico).
   - Créer le cluster : `kind create cluster --name netops --config kind-config.yaml`.
2. **Déployer votre API `netops-api`** (Phase 05) :
   - Charger l'image locale dans kind (`kind load docker-image netops-api:0.1.0 --name netops`).
   - Créer les manifests YAML : `Namespace`, `ConfigMap` (contenant `routers.yaml`), `Deployment` (3 replicas, `requests/limits`, `readinessProbe` et `livenessProbe` sur `/health`), `Service` (`ClusterIP`).
3. **Tester l'auto-healing et le scaling** :
   - Supprimer un pod avec `kubectl delete pod <nom>` et observer sa recréation immédiate.
   - Passer à 5 replicas puis revenir à 3 (`kubectl scale`), tester un `kubectl port-forward` pour interroger `/routers`.
4. **Tester un rolling update & rollback** :
   - Modifier la réponse de l'API, builder `0.2.0`, mettre à jour le Deployment (`kubectl rollout status ...`) puis simuler un rollback (`kubectl rollout undo`).
5. **Bonus réseau (fortement recommandé pour vous)** :
   - Installer **Calico** ou **Cilium** sur le cluster et vérifier le routage inter-pods.
   - *(Bonus avancé)* Explorer **MetalLB en mode BGP** pairé avec un conteneur FRR pour annoncer les VIP des Services Kubernetes en BGP !

## Checklist de validation

- [ ] Je comprends le rôle des composants du Control Plane et des Worker Nodes.
- [ ] Je sais créer/déboguer un `Deployment`, `Service`, `ConfigMap`, `Secret` et lire des logs (`kubectl logs`, `kubectl describe`, `kubectl exec`).
- [ ] Mon API tourne sur 3 replicas avec `readinessProbe`, `livenessProbe` et `resources`.
- [ ] J'ai observé l'auto-healing, un rolling update et un rollback.
- [ ] Je comprends le rôle du CNI (Calico/Cilium/Multus) et le lien avec les CNF 5G.

## Ressources officielles

- Documentation Kubernetes : https://kubernetes.io/docs/
- Documentation kind : https://kind.sigs.k8s.io/
- Documentation Cilium : https://docs.cilium.io/
- Documentation Calico : https://docs.tigera.io/calico/latest/about/
- Documentation Helm : https://helm.sh/docs/
