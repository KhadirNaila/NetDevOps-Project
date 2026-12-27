# Phase 04 — Automatisation & gestion de configuration (Ansible) (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Installation Ansible

```bash
cd /mnt/c/Users/samy-/Desktop/learning_devops/04-ansible-automatisation
python3 -m venv .venv && source .venv/bin/activate
pip install ansible ansible-lint
ansible --version
# Installer la collection FRR si vous choisissez l'Option A :
ansible-galaxy collection install frr.frr
```

## Code du corrigé

### docker-compose.yml (lab BGP 3 routeurs FRR)

```yaml
services:
  r1:
    image: quay.io/frrouting/frr:9.1.0
    container_name: r1
    privileged: true
    networks:
      link_r1_r2: { ipv4_address: 172.20.12.1 }
      link_r1_r3: { ipv4_address: 172.20.13.1 }
  r2:
    image: quay.io/frrouting/frr:9.1.0
    container_name: r2
    privileged: true
    networks:
      link_r1_r2: { ipv4_address: 172.20.12.2 }
  r3:
    image: quay.io/frrouting/frr:9.1.0
    container_name: r3
    privileged: true
    networks:
      link_r1_r3: { ipv4_address: 172.20.13.3 }

networks:
  link_r1_r2:
    ipam: { config: [{ subnet: 172.20.12.0/24 }] }
  link_r1_r3:
    ipam: { config: [{ subnet: 172.20.13.0/24 }] }
```

### ansible.cfg

```ini
[defaults]
inventory = inventory/hosts.yaml
roles_path = roles
host_key_checking = False
retry_files_enabled = False
```

### inventory/hosts.yaml (installer community.docker si besoin)

```yaml
all:
  children:
    routers:
      vars:
        ansible_connection: community.docker.docker
        ansible_user: root
      hosts:
        r1: {}
        r2: {}
        r3: {}
```

### Exemple inventory/host_vars/r1.yaml

```yaml
# inventory/host_vars/r1.yaml
router_hostname: R1
loopback_ip: 10.0.0.1
bgp_asn: 65001
bgp_neighbors:
  - ip: 172.20.12.2
    remote_as: 65001
    description: PEER-R2-iBGP
  - ip: 172.20.13.3
    remote_as: 65002
    description: PEER-R3-eBGP
```

### roles/bgp_config/tasks/main.yaml

```yaml
---
- name: Activer le daemon bgpd dans /etc/frr/daemons
  ansible.builtin.lineinfile:
    path: /etc/frr/daemons
    regexp: '^bgpd='
    line: 'bgpd=yes'
  notify: Redemarrer FRR

- name: Creer le repertoire /etc/netops si absent
  ansible.builtin.file:
    path: /etc/netops
    state: directory
    mode: "0755"

- name: Deployer la configuration BGP cible depuis Jinja2
  ansible.builtin.template:
    src: bgp.j2
    dest: /etc/frr/frr.conf
    owner: frr
    group: frr
    mode: "0640"
  notify: Recharger FRR
```

### roles/bgp_config/handlers/main.yaml

```yaml
---
- name: Redemarrer FRR
  ansible.builtin.command: /usr/lib/frr/frrinit.sh restart
  changed_when: true

- name: Recharger FRR
  ansible.builtin.command: /usr/lib/frr/frrinit.sh reload
  changed_when: true
```

### roles/bgp_config/templates/bgp.j2

```jinja2
frr defaults traditional
hostname {{ router_hostname }}
log syslog informational
service integrated-vtysh-config
!
interface lo
 ip address {{ loopback_ip }}/32
!
router bgp {{ bgp_asn }}
 bgp router-id {{ loopback_ip }}
 no bgp ebgp-requires-policy
{% for n in bgp_neighbors %}
 neighbor {{ n.ip }} remote-as {{ n.remote_as }}
 neighbor {{ n.ip }} description {{ n.description }}
{% endfor %}
 !
 address-family ipv4 unicast
  network {{ loopback_ip }}/32
{% for n in bgp_neighbors %}
  neighbor {{ n.ip }} activate
{% endfor %}
 exit-address-family
!
```

### playbooks/configure.yaml

```yaml
---
- name: Configurer BGP sur les routeurs FRR
  hosts: routers
  gather_facts: false
  roles:
    - role: bgp_config
```

### playbooks/verify.yaml

```yaml
---
- name: Verifier que les sessions BGP sont Established
  hosts: routers
  gather_facts: false
  tasks:
    - name: Recuperer le resume BGP en JSON depuis FRR
      ansible.builtin.command: vtysh -c "show bgp ipv4 unicast summary json"
      register: bgp_raw
      changed_when: false

    - name: Parser le JSON BGP
      ansible.builtin.set_fact:
        bgp_data: "{{ bgp_raw.stdout | from_json }}"

    - name: Verifier chaque voisin BGP
      ansible.builtin.assert:
        that:
          - bgp_data.peers[item.ip].state == "Established"
        fail_msg: "Session BGP vers {{ item.ip }} non etablie !"
        success_msg: "Session BGP vers {{ item.ip }} OK (Established)"
      loop: "{{ bgp_neighbors }}"
```
