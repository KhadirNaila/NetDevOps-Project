# Phase 04 — Automatisation & gestion de configuration (Ansible)

- **Durée indicative** : 1 semaine
- **Objectif** : automatiser la configuration de serveurs Linux et d'équipements réseau de manière **idempotente** et **sans agent** (*agentless*).

## Prérequis & outils

Dans WSL2 (Ubuntu) :
```bash
# Dans votre environnement Python ou via pipx
pip install ansible ansible-lint
```
- **Option lab serveur (simple)** : Docker + 3 conteneurs Ubuntu/SSH (ou Alpine + OpenSSH).
- **Option lab réseau (idéale pour votre profil)** : [Containerlab](https://containerlab.dev/) avec 3 routeurs **FRR (FRRouting)** pour manipuler de vrais peerings BGP/IS-IS dans des conteneurs légers.

## Concepts théoriques à comprendre

- **Architecture agentless** : pas de logiciel à installer sur les cibles (communication via SSH pour Linux, SSH/NETCONF/RESTCONF/HTTP API pour le réseau).
- **Inventaire (`inventory.ini` ou `inventory.yaml`)** : liste des hôtes, groupes, variables (`host_vars/`, `group_vars/`).
- **Playbook & Tasks** : fichier YAML déclarant les actions ordonnées à exécuter.
- **Modules** : briques idempotentes prêtes à l'emploi (`apt`, `template`, `copy`, `service`, `lineinfile`, collections réseau `cisco.ios`, `frr.frr`, `ansible.netcommon`).
- **Handlers** : tâches déclenchées uniquement lorsqu'une tâche amont change réellement (`notify` — ex. redémarrer/recharger un service uniquement si le fichier de config a changé).
- **Templates Jinja2** : réutilisation directe de vos acquis de la Phase 01 avec le module `ansible.builtin.template`.
- **Rôles** : structurer proprement un projet Ansible réutilisable (`tasks/`, `templates/`, `vars/`, `handlers/`, `defaults/`).
- **Mode simulation** : `--check --diff` (*dry-run*) pour voir exactement ce qui va changer sans rien modifier.
- **Ansible Vault** : chiffrer les mots de passe / clés sensibles (avant d'aborder Vault/SOPS en Phase 12).

## Cas d'usage concrets (lien réseau / télécoms)

- Déployer une configuration BGP / IS-IS / VLAN / ACL standardisée sur un parc entier de routeurs.
- Configurer de façon reproductible une flotte de serveurs Linux (durcissement SSH, paquets, supervision).
- Auditer l'état opérationnel (collecter `show bgp summary`, vérifier la conformité et détecter un *drift*).

## Mini-TP

### Parcours principal (3 cibles Linux/FRR locales)
1. Créer une topologie locale à 3 nœuds (3 conteneurs Docker accessibles en SSH ou 3 routeurs **FRR** via Containerlab).
2. Structurer un dossier Ansible propre :
   - `ansible.cfg`
   - `inventory/hosts.yaml` (avec `group_vars/all.yaml` et `host_vars/R1.yaml`, etc.)
   - `templates/bgp.j2` (ou config de service Linux si vous commencez sans FRR)
   - `playbooks/configure.yaml`
3. Exécuter le playbook en mode simulation d'abord :
   ```bash
   ansible-playbook -i inventory/hosts.yaml playbooks/configure.yaml --check --diff
   ```
4. Appliquer le playbook pour de vrai, puis vérifier le résultat (ex. `show ip bgp summary` sur FRR ou état des services sur Linux).
5. **Test d'idempotence** : relancer exactement la même commande et vérifier que toutes les cibles affichent **`changed=0`**.
6. Refactoriser le playbook en un **rôle** Ansible propre et passer `ansible-lint` sans erreur critique.

### Bonus (réseau)
- Ajouter un playbook `verify.yaml` qui vérifie automatiquement que toutes les sessions BGP sont à l'état `Established` (avec `assert`).

## Checklist de validation

- [ ] Je comprends le rôle de l'inventaire, des `host_vars`/`group_vars`, des modules, des handlers et des rôles.
- [ ] J'ai exécuté un playbook avec `--check --diff` avant d'appliquer.
- [ ] Mon playbook génère et déploie une configuration via Jinja2.
- [ ] Au 2e lancement consécutif, Ansible rapporte `changed=0` (idempotence prouvée).
- [ ] `ansible-lint` valide le projet et le travail est mergé via une PR Git.

## Ressources officielles

- Documentation Ansible : https://docs.ansible.com/
- Documentation Containerlab : https://containerlab.dev/
