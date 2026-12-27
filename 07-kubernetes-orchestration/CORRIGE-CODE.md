# Phase 07 — Orchestration de conteneurs (Kubernetes & CNI) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Installation outils Kubernetes

```bash
# kind
curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.26.0/kind-linux-amd64
chmod +x ./kind && sudo mv ./kind /usr/local/bin/kind

# kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl && sudo mv kubectl /usr/local/bin/kubectl

# helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

kind version && kubectl version --client && helm version
```

## Code du corrigé

### kind-config.yaml

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
networking:
  disableDefaultCNI: true   # permet d'installer Calico ou Cilium (support NetworkPolicy !)
  podSubnet: "10.244.0.0/16"
nodes:
  - role: control-plane
  - role: worker
  - role: worker
```

### Création cluster + CNI Calico

```bash
kind create cluster --name netops --config kind-config.yaml

# Installer Calico (CNI avec support BGP + NetworkPolicies)
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.29.1/manifests/calico.yaml
kubectl wait --for=condition=Ready nodes --all --timeout=180s

# Charger votre image Docker locale dans les nœuds kind
kind load docker-image netops-api:0.1.0 --name netops
```

### k8s/00-namespace.yaml

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: netops
```

### k8s/01-configmap.yaml

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: netops-routers
  namespace: netops
data:
  routers.yaml: |
    routers:
      - hostname: R1
        loopback_ip: 10.0.0.1
        asn: 65001
        neighbors:
          - ip: 10.0.0.2
            remote_as: 65001
            description: PEER-R2-iBGP
      - hostname: R2
        loopback_ip: 10.0.0.2
        asn: 65001
        neighbors:
          - ip: 10.0.0.1
            remote_as: 65001
            description: PEER-R1-iBGP
```

### k8s/02-deployment.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: netops-api
  namespace: netops
  labels:
    app: netops-api
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0   # zéro coupure pendant la mise à jour !
      maxSurge: 1
  selector:
    matchLabels:
      app: netops-api
  template:
    metadata:
      labels:
        app: netops-api
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: api
          image: netops-api:0.1.0
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8000
              name: http
          env:
            - name: INVENTORY_PATH
              value: /app/data/routers.yaml
          resources:
            requests:
              cpu: "50m"
              memory: "64Mi"
            limits:
              cpu: "250m"
              memory: "128Mi"
          readinessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 3
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /health
              port: http
            initialDelaySeconds: 10
            periodSeconds: 10
          volumeMounts:
            - name: routers-vol
              mountPath: /app/data/routers.yaml
              subPath: routers.yaml
              readOnly: true
      volumes:
        - name: routers-vol
          configMap:
            name: netops-routers
```

### k8s/03-service.yaml

```yaml
apiVersion: v1
kind: Service
metadata:
  name: netops-api
  namespace: netops
  labels:
    app: netops-api
spec:
  type: ClusterIP
  selector:
    app: netops-api
  ports:
    - name: http
      port: 80
      targetPort: http
```
