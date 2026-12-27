# Phase 11 — Observabilité & Télémétrie

- **Durée indicative** : 1 semaine
- **Objectif** : savoir ce qui se passe dans vos services et votre infrastructure en temps réel, alerter sur les vrais symptômes, et faire le pont avec la télémétrie réseau moderne (**gNMI / OpenConfig** vs SNMP).

## Prérequis & outils

- Cluster **kind** actif (Phase 07) et `helm`.
- Vérifier que vous avez assez de RAM libre dans WSL2 (`free -h`) — la stack `kube-prometheus-stack` consomme environ 1 à 1,5 Go.

## Concepts théoriques à comprendre

### 1. Monitoring vs Observabilité
- **Monitoring** : savoir *si* quelque chose est cassé (seuils connus : CPU > 90%, lien BGP Down).
- **Observabilité** : pouvoir comprendre *pourquoi* un comportement inattendu survient à partir des signaux émis par le système.

### 2. Les 3 piliers de l'observabilité
1. **Métriques** (séries temporelles numériques) : **Prometheus** (modèle *pull* via scraping HTTP `/metrics`), requêtes **PromQL**, visualisation **Grafana**.
2. **Logs** (événements textuels/JSON horodatés) : **Loki** (léger, parfait en local) ou ELK/OpenSearch.
3. **Traces** (suivi d'une requête à travers plusieurs microservices) : **OpenTelemetry** + Jaeger/Tempo.

### 3. Alerting & bonnes pratiques
- **Alertmanager** : déduplication, regroupement, routage des alertes.
- Alerter sur les **symptômes** utilisateur (taux d'erreur HTTP 5xx, latence élevée, disponibilité < objectif) plutôt que uniquement sur des causes brutes.

### 4. Pont réseau / télécoms : gNMI vs SNMP
- **SNMP** : ancien, *polling* périodique lourd, OID peu pratiques.
- **Streaming Telemetry (`gNMI` / `OpenConfig` / `gRPC`)** : push structuré en temps réel à la seconde (compatible avec des collecteurs comme `gNMIc` / Telegraf → Prometheus → Grafana).

## Cas d'usage concrets (lien réseau / télécoms)

- Suivre l'état et le *flap* des sessions BGP, l'utilisation des liens, les drops et les erreurs d'interfaces en temps réel.
- Mesurer la latence et le taux d'erreur de vos API NetOps et corréler avec les déploiements (ArgoCD).

## Mini-TP

1. Installer `kube-prometheus-stack` (Prometheus + Grafana + Alertmanager) dans votre cluster `kind` via **Helm** (dans un namespace `monitoring`).
2. **Instrumenter votre API `netops-api`** :
   - Ajouter `prometheus-client` (ou `prometheus-fastapi-instrumentator`) pour exposer des métriques sur `/metrics` (nombre de requêtes par route/code HTTP, latence).
   - Créer une métrique métier simple (ex. gauge `netops_routers_total` donnant le nombre de routeurs chargés dans l'inventaire).
   - Configurer un `ServiceMonitor` pour que Prometheus scrape automatiquement votre API.
3. Ouvrir **Grafana** en `port-forward`, explorer les métriques via **PromQL** et créer un petit **dashboard** contenant :
   - le nombre de pods `netops-api` prêts,
   - le nombre de requêtes/seconde et le taux d'erreur,
   - la gauge `netops_routers_total`,
   - la consommation CPU/RAM.
4. Ajouter une règle d'alerte **`PrometheusRule`** (ex. déclenchée si moins de 2 replicas de `netops-api` sont disponibles pendant 1 minute) et tester son déclenchement en scalant à 1 replica.
5. *(Bonus)* Ajouter un déploiement rapide de **Loki** pour interroger les logs des pods dans Grafana.

## Checklist de validation

- [ ] Je connais les 3 piliers (métriques, logs, traces) et leurs outils standards.
- [ ] Je sais expliquer la différence entre *pull* (Prometheus), *push* et le *streaming telemetry* (gNMI vs SNMP).
- [ ] Mon API expose `/metrics` et Prometheus collecte bien ses données.
- [ ] J'ai construit un dashboard Grafana utile et déclenché une alerte `PrometheusRule` en conditions réelles.

## Ressources officielles

- Documentation Prometheus : https://prometheus.io/docs/
- Documentation Grafana : https://grafana.com/docs/
- Documentation OpenTelemetry : https://opentelemetry.io/docs/
- Documentation gNMIc (télémétrie réseau) : https://gnmic.openconfig.net/
