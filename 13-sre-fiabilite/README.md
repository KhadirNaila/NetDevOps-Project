# Phase 13 — Fiabilité & Pratiques SRE

- **Durée indicative** : 3 à 5 jours
- **Objectif** : mesurer objectivement la fiabilité d'un service, gérer les incidents méthodiquement et améliorer la résilience grâce à des retours d'expérience constructifs.

## Prérequis & outils

- Cluster **kind** avec `netops-api` (Phase 07) et la stack **Prometheus + Grafana** (Phase 11).
- Un outil de génération de charge léger dans WSL2 : **[k6](https://grafana.com/docs/k6/latest/)** (ou `hey` / `wrk`).

## Concepts théoriques à comprendre

### 1. SLI, SLO, SLA & Error Budget
Très proche de vos notions de **QoS et SLA télécoms**, formalisées pour l'exploitation logicielle :
- **SLI (*Service Level Indicator*)** : métrique mesurée concrètement (ex. *pourcentage de requêtes HTTP non-5xx*, *latence p95 < 200 ms*).
- **SLO (*Service Level Objective*)** : objectif interne que l'équipe s'engage à tenir (ex. *99,9% de disponibilité sur 30 jours*).
- **SLA (*Service Level Agreement*)** : engagement contractuel avec le client (souvent moins strict que le SLO, avec pénalités).
- **Error Budget** : marge d'erreur tolérée = `100% - SLO` (ex. pour 99,9% sur 30 jours, environ **43 minutes** d'indisponibilité autorisées). Tant qu'il reste du budget, on livre vite des fonctionnalités ; s'il est épuisé, on gèle les features et on investit dans la fiabilité.

### 2. Gestion d'incident & Post-mortem sans blâme
- Rôles clairs pendant un incident majeur : *Incident Commander* (coord.), *Operations* (actions techniques), *Comms* (communication).
- **Blameless post-mortem** : on ne cherche pas *qui* a fauté, mais *comment le système a permis* à l'erreur d'arriver (manque de test, manque de garde-fou CI, manque d'alerte, doc obsolète).
- Actions concrètes et datées (*action items*) pour éviter que le même incident ne se reproduise.

### 3. Tests de résilience (*Chaos Engineering* de base)
- Formuler une hypothèse (*« si un pod tombe sous charge, l'API reste disponible sans erreur »*).
- Injecter une panne contrôlée en environnement de test (arrêt de pod, perte réseau, latence artificielle).
- Mesurer l'impact réel, puis corriger les faiblesses découvertes.

### 4. Éliminer le *toil*
- Le *toil* est le travail manuel, répétitif et sans valeur ajoutée durable (ex. copier-coller des commandes ou redémarrer un service à la main). Objectif SRE : automatiser pour le réduire.

## Cas d'usage concrets (lien réseau / télécoms)

- Définir des SLO clairs sur la disponibilité de vos services OSS/BSS, API réseau ou plateformes 5G.
- Tester la résilience d'une topologie (coupure d'un lien BGP/IS-IS dans Containerlab, redémarrage de pods K8s) pour valider la convergence et l'impact utilisateur.

## Mini-TP (Exercice de synthèse final)

1. **Définir 2 SLO** pour `netops-api` dans un fichier `slo.md` :
   - **Disponibilité** : ex. 99,5% de réponses `< 500` sur `/routers`.
   - **Latence** : ex. p95 < 150 ms.
   - Calculer l'*error budget* mensuel correspondant.
2. **Simuler du trafic** avec `k6` (ou `hey`) pendant 2 à 3 minutes vers `netops-api` (via port-forward ou Service local).
3. **Expérience de chaos contrôlée** :
   - Hypothèse : *« si je supprime 1 pod sur 3 pendant le trafic, le taux d'erreur reste < 1% »*.
   - Supprimer un pod avec `kubectl delete pod ...` pendant la charge, observer Grafana et le rapport `k6`.
   - Recommencer en supprimant tous les pods d'un coup (ou en mettant `replicas: 0`) pour observer l'alerte Prometheus se déclencher.
4. **Rédiger un mini post-mortem sans blâme** (`post-mortem-01.md`) :
   - Résumé & impact
   - Timeline (heure par heure / minute par minute)
   - Cause racine technique
   - Ce qui a bien fonctionné (détection, auto-healing, rollback GitOps)
   - 3 actions concrètes d'amélioration (ex. ajouter un `PodDisruptionBudget`, ajuster la `readinessProbe`, renforcer un test CI).

## Checklist de validation

- [ ] Je sais distinguer SLI, SLO, SLA et calculer un *error budget*.
- [ ] J'ai exécuté un test de charge et une panne contrôlée tout en observant Grafana/Alertmanager.
- [ ] J'ai rédigé un post-mortem sans blâme contenant des actions correctives concrètes.
- [ ] Félicitations : vous avez parcouru tout le cycle **NetDevOps** de bout en bout sur votre projet fil rouge !

## Ressources officielles

- Google SRE Book (gratuit en ligne) : https://sre.google/sre-book/table-of-contents/
- Documentation Grafana k6 : https://grafana.com/docs/k6/latest/
