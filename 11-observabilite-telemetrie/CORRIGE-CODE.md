# Phase 11 — Observabilité & Télémétrie (Prometheus, Grafana, gNMI) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Code du corrigé

### Installation Prometheus + Grafana + Alertmanager

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

helm install monitoring prometheus-community/kube-prometheus-stack   --namespace monitoring --create-namespace   --set prometheus.prometheusSpec.serviceMonitorSelectorNilUsesHelmValues=false

# Récupérer le mot de passe admin Grafana
kubectl get secret -n monitoring monitoring-grafana   -o jsonpath="{.data.admin-password}" | base64 -d && echo

# Accès locaux :
kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80
kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090
```

### Ajout métriques Prometheus dans app/main.py

```python
# Ajouter dans requirements.txt :
# prometheus-client==0.21.1
# prometheus-fastapi-instrumentator==7.0.0

from prometheus_client import Gauge
from prometheus_fastapi_instrumentator import Instrumentator

ROUTERS_TOTAL = Gauge("netops_routers_total", "Nombre de routeurs dans l'inventaire YAML")

# Après creation de `app = FastAPI(...)` :
Instrumentator().instrument(app).expose(app, endpoint="/metrics")

@app.get("/routers")
def list_routers() -> list[dict]:
    routers = load_routers()
    ROUTERS_TOTAL.set(len(routers))
    return routers
```

### k8s/04-servicemonitor.yaml

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: netops-api-monitor
  namespace: monitoring
spec:
  namespaceSelector:
    matchNames:
      - netops
  selector:
    matchLabels:
      app: netops-api
  endpoints:
    - port: http
      path: /metrics
      interval: 15s
```

### k8s/05-prometheusrule.yaml

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: netops-api-alerts
  namespace: monitoring
spec:
  groups:
    - name: netops.rules
      rules:
        - alert: NetOpsLowReplicas
          expr: kube_deployment_status_replicas_available{namespace="netops",deployment="netops-api"} < 2
          for: 1m
          labels:
            severity: warning
          annotations:
            summary: "Moins de 2 replicas disponibles pour netops-api"
            description: "Seulement {{ $value }} pod(s) dispo depuis plus d'1 minute."
```

### Exemples PromQL

```promql
# 1) Requêtes par seconde sur les 5 dernières minutes
sum(rate(http_requests_total{namespace="netops"}[5m]))

# 2) Taux d'erreur HTTP 5xx (%)
100 * sum(rate(http_requests_total{namespace="netops",status=~"5.."}[5m]))
    / clamp_min(sum(rate(http_requests_total{namespace="netops"}[5m])), 0.001)

# 3) Latence p95 (secondes)
histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{namespace="netops"}[5m])) by (le))

# 4) Nombre de routeurs suivis (métrique métier)
max(netops_routers_total)
```
