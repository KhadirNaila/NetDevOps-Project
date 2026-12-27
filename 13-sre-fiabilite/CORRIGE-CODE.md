# Phase 13 — Fiabilité & Pratiques SRE (SLI/SLO, Chaos, Post-mortem) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Installation k6

```bash
# Option sans installation (conteneur Docker) ou binaire local
docker run --rm grafana/k6:0.55.0 version
# ou installation apt Ubuntu :
sudo gpg -k && curl -fsSL https://dl.k6.io/key.gpg | sudo gpg --dearmor -o /usr/share/keyrings/k6-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
sudo apt update && sudo apt install -y k6
```

## Code du corrigé

### 13-sre-fiabilite/slo.md

```markdown
# SLO — netops-api (fenetre glissante : 30 jours = 43 200 min)

## SLO 1 : Disponibilite
- SLI  : ratio requetes HTTP non-5xx sur /routers et /health
- Cible: >= 99.5 %
- Error Budget : 0.5 % -> 216 min (3h36) max / 30 jours
- PromQL :
  1 - (sum(rate(http_requests_total{namespace="netops",status=~"5.."}[30d]))
       / sum(rate(http_requests_total{namespace="netops"}[30d])))

## SLO 2 : Latence
- SLI  : 95e percentile (p95) du temps de reponse
- Cible: < 150 ms
- Error Budget : max 5 % des requetes au-dessus de 150 ms
```

### 13-sre-fiabilite/load-test.js

```javascript
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 20,           // 20 utilisateurs virtuels simultanés
  duration: "2m",    // pendant 2 minutes
  thresholds: {
    http_req_failed: ["rate<0.01"],      // < 1% d'erreurs (aligné SLO)
    http_req_duration: ["p(95)<150"],    // p95 < 150 ms
  },
};

export default function () {
  const res = http.get("http://localhost:8080/routers");
  check(res, {
    "status is 200": (r) => r.status === 200,
    "latency < 150ms": (r) => r.timings.duration < 150,
  });
  sleep(0.2);
}
```

### k8s/07-pdb.yaml

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: netops-api-pdb
  namespace: netops
spec:
  minAvailable: 2       # empêche la maintenance de tuer plus d'1 pod sur 3 à la fois !
  selector:
    matchLabels:
      app: netops-api
```

### 13-sre-fiabilite/post-mortem-01.md

```markdown
# Post-Mortem #01 — Indisponibilite simulee de netops-api

- **Date** : 2026-XX-XX
- **Gravite** : SEV-2 (exercice controle)
- **Duree d'impact** : 1 min 40 s
- **Error budget consomme** : 1.67 min / 216 min (0.77 % du budget mensuel)

## Resume & Impact
Lors du test de charge (20 VUs), la mise a 0 replica du Deployment a provoque
un taux d'erreur de 100 % pendant 1m40 jusqu'a la restauration des pods.

## Timeline (UTC+1)
- 14:00 — Debut du test k6 (latence p95 ~18 ms, 0 % erreur).
- 14:00:30 — Suppression d'1 pod sur 3 : 0 erreur observee, auto-healing OK.
- 14:01:00 — Scale manuel a 0 replica (simulation d'erreur humaine).
- 14:02:00 — Alerte `NetOpsLowReplicas` passe en Firing dans Alertmanager.
- 14:02:40 — Self-heal ArgoCD / restauration a 3 replicas : trafic retabli.

## Cause racine
Simulation d'une action manuelle destructrice sans garde-fou d'exploitation.

## Ce qui a bien fonctionne
- Auto-healing transparent lors de la perte d'1 pod sur 3.
- Detection automatique via PrometheusRule en 60 s.

## Actions correctives
1. [P0] Activer le `selfHeal: true` d'ArgoCD sur l'environnement cible.
2. [P1] Ajouter un `PodDisruptionBudget` (`minAvailable: 2`) contre les drains trop agressifs.
3. [P2] Restreindre les droits RBAC humains en lecture seule en production (seul Git deploie).
```
