# Phase 12 — DevSecOps

- **Durée indicative** : 4 à 5 jours
- **Objectif** : intégrer la sécurité **dès le début du cycle** (*shift-left security*) : images, code IaC, secrets, droits d'accès et cloisonnement réseau.

## Prérequis & outils

Dans WSL2 (Ubuntu) :
- **[Trivy](https://aquasecurity.github.io/trivy/)** (scanner tout-en-un : images Docker, dépôts Git, code Terraform, manifests Kubernetes).
- **[SOPS](https://github.com/getsops/sops) + [age](https://github.com/FiloSottile/age)** (chiffrement simple et sûr de fichiers secrets dans Git) — ou **HashiCorp Vault** en mode dev local dans Docker.

## Concepts théoriques à comprendre

### 1. Gestion des secrets
- Règle absolue : **aucun secret en clair dans Git** (tokens, clés SSH, mots de passe SNMP/NETCONF, clés API).
- Que faire si un secret fuite ? Le considérer compromis, **effectuer une rotation immédiate** (le supprimer de Git ne suffit pas, il reste dans l'historique).
- Outils : **SOPS + age**, **HashiCorp Vault**, External Secrets Operator, GitHub Secrets.

### 2. Sécurité de la supply chain & scans automatisés (Shift-Left)
- **Scan d'images Docker** : détecter les vulnérabilités (CVE) dans les paquets OS et bibliothèques Python.
- **Scan IaC & Kubernetes** : repérer les mauvaises configurations (ex. conteneur en `root`, `privileged: true`, ports ouverts à `0.0.0.0/0`).
- **Secret scanning** : détecter automatiquement une clé ou un mot de passe commité par erreur (`gitleaks` ou intégré à Trivy).

### 3. Principe du moindre privilège & Zero Trust
- **RBAC (Kubernetes)** : chaque service/utilisateur n'a que les droits strictement nécessaires (éviter `cluster-admin`).
- **Pod Security / Durcissement** : utilisateur non-root, système de fichiers en lecture seule si possible, suppression des capabilities Linux inutiles.
- **NetworkPolicies** : par défaut dans K8s, *tout le monde peut parler à tout le monde*. On applique une politique *default-deny* puis on n'ouvre que les flux légitimes (même logique qu'une ACL/firewall).

## Cas d'usage concrets (lien réseau / télécoms)

- Protéger les identifiants d'accès à un backbone MPLS/BGP et aux contrôleurs 5G.
- Empêcher un pod compromis d'accéder à l'ensemble du cluster ou aux API internes (*mouvement latéral*).
- Intégrer des contrôles de sécurité automatiques dans la CI pour éviter d'envoyer une image vulnérable en production.

## Mini-TP

1. **Scanner votre projet avec Trivy** :
   - Lancer `trivy image netops-api:0.1.0` et analyser les vulnérabilités `HIGH` / `CRITICAL`.
   - Lancer `trivy config .` sur vos dossiers `infra/` (Terraform) et `k8s/` (manifests) et `trivy fs .` pour vérifier l'absence de secrets.
   - Corriger au moins **2 problèmes détectés** (ex. mise à jour de l'image de base/paquets Python, `USER` non-root, `readOnlyRootFilesystem`, ou `allowPrivilegeEscalation: false` dans K8s).
2. **Intégrer Trivy dans GitHub Actions** (Phase 08) pour scanner l'image à chaque build.
3. **Cloisonnement réseau Kubernetes** :
   - Créer une **`NetworkPolicy`** sur le namespace de `netops-api` qui applique un *default-deny* en entrée, puis n'autorise que le trafic depuis Prometheus (pour `/metrics`) et le pod de test/ingress légitime.
   - Vérifier avec un pod `curl` dans un autre namespace que l'accès est bien bloqué (*timeout*). *(Note : nécessite un CNI qui applique les NetworkPolicies, comme Calico ou Cilium, pas le CNI minimal par défaut de kind !)*
4. **Chiffrer un secret dans Git** :
   - Générer une paire de clés `age`, créer un fichier `secret.yaml` chiffré avec `sops` (ne commiter que le fichier chiffré et jamais la clé privée !).
   - *(Bonus)* Lancer un serveur **Vault** en mode dev local dans Docker pour tester la lecture/écriture d'un secret via CLI/API.

## Checklist de validation

- [ ] J'ai scanné mon image Docker et mes configs IaC/K8s avec Trivy et corrigé des findings réels.
- [ ] J'ai compris pourquoi la rotation d'un secret fuité est obligatoire.
- [ ] Une `NetworkPolicy` *default-deny* + règles explicites est testée et vérifiée (avec Calico/Cilium).
- [ ] J'ai chiffré un fichier de secrets avec `sops + age` (ou manipulé Vault en dev).

## Ressources officielles

- Documentation Trivy : https://aquasecurity.github.io/trivy/
- Documentation SOPS : https://github.com/getsops/sops
- Documentation HashiCorp Vault : https://developer.hashicorp.com/vault/docs
- NetworkPolicies Kubernetes : https://kubernetes.io/docs/concepts/services-networking/network-policies/
