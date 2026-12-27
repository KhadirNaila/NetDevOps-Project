# Phase 01 — Python pour l'automatisation : API REST, JSON/YAML & Jinja2 (Code prêt à copier-coller)

Tous les blocs de code et commandes de cette phase avec l'**indentation exacte** (espaces préservés), sans problème de copier-coller PDF.

## Commandes de préparation / TP

### Terminal Ubuntu (WSL2)

```bash
cd /mnt/c/Users/samy-/Desktop/learning_devops/01-python-api-templates
sudo apt update && sudo apt install -y python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
pip install requests pyyaml jinja2
mkdir -p templates output
```

### Test HTTP en direct

```bash
curl -i https://jsonplaceholder.typicode.com/users/1
curl -i https://jsonplaceholder.typicode.com/users/9999   # observer la 404
```

## Code du corrigé

### Structure cible

```text
01-python-api-templates/
├── .venv/                   # environnement virtuel (jamais commité dans Git !)
├── fetch_api.py             # Partie A : appel REST + export JSON/YAML
├── users.json               # généré par fetch_api.py
├── users.yaml               # généré par fetch_api.py
├── routers.yaml             # Partie B : source de vérité YAML
├── templates/
│   └── bgp.j2               # modèle Jinja2 indépendant des données
├── generate_configs.py      # validation + rendu Jinja2
└── output/
    ├── R1.cfg
    ├── R2.cfg
    └── R3.cfg
```

### fetch_api.py

```python
from __future__ import annotations

import json
import sys
from pathlib import Path

import requests
import yaml

API_URL = "https://jsonplaceholder.typicode.com/users"
TIMEOUT_SECONDS = 5


def fetch_users(url: str) -> list[dict]:
    """Interroge l'API REST et retourne les utilisateurs filtrés."""
    headers = {"Accept": "application/json"}

    # timeout obligatoire + raise_for_status() pour transformer 4xx/5xx en exception
    response = requests.get(url, headers=headers, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()

    raw_users = response.json()
    filtered: list[dict] = []
    for user in raw_users:
        filtered.append(
            {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "company": user["company"]["name"],
            }
        )
    return filtered


def save_outputs(users: list[dict], base_dir: Path) -> None:
    json_path = base_dir / "users.json"
    yaml_path = base_dir / "users.yaml"

    with json_path.open("w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

    with yaml_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(users, f, sort_keys=False, allow_unicode=True)

    print(f"OK : {len(users)} utilisateurs écrits dans {json_path.name} et {yaml_path.name}")


def main() -> int:
    try:
        users = fetch_users(API_URL)
    except requests.Timeout:
        print(f"ERREUR : timeout dépassé ({TIMEOUT_SECONDS}s) sur {API_URL}", file=sys.stderr)
        return 1
    except requests.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "?"
        print(f"ERREUR HTTP {code} lors de l'appel à {API_URL}", file=sys.stderr)
        return 1
    except requests.RequestException as exc:
        print(f"ERREUR réseau : {exc}", file=sys.stderr)
        return 1

    save_outputs(users, Path(__file__).resolve().parent)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

### routers.yaml

```yaml
routers:
  - hostname: R1
    loopback_ip: 10.0.0.1
    router_id: 10.0.0.1
    asn: 65001
    networks:
      - 10.0.0.1/32
      - 192.168.10.0/24
    neighbors:
      - ip: 10.0.0.2
        remote_as: 65001
        description: PEER-R2-iBGP
      - ip: 172.16.13.3
        remote_as: 65002
        description: PEER-R3-eBGP

  - hostname: R2
    loopback_ip: 10.0.0.2
    router_id: 10.0.0.2
    asn: 65001
    networks:
      - 10.0.0.2/32
      - 192.168.20.0/24
    neighbors:
      - ip: 10.0.0.1
        remote_as: 65001
        description: PEER-R1-iBGP

  - hostname: R3
    loopback_ip: 10.0.0.3
    router_id: 10.0.0.3
    asn: 65002
    networks:
      - 10.0.0.3/32
      - 192.168.30.0/24
    neighbors:
      - ip: 172.16.13.1
        remote_as: 65001
        description: PEER-R1-eBGP
```

### templates/bgp.j2

```jinja2
! ============================================
! Config generee automatiquement par Jinja2
! Routeur : {{ router.hostname }} (AS {{ router.asn }})
! ============================================
hostname {{ router.hostname }}
!
interface lo
 ip address {{ router.loopback_ip }}/32
!
router bgp {{ router.asn }}
 bgp router-id {{ router.router_id }}
 no bgp default ipv4-unicast
{% for neighbor in router.neighbors %}
 ! {% if neighbor.remote_as == router.asn %}Session iBGP{% else %}Session eBGP{% endif %} - {{ neighbor.description }}
 neighbor {{ neighbor.ip }} remote-as {{ neighbor.remote_as }}
 neighbor {{ neighbor.ip }} description {{ neighbor.description }}
 {% if neighbor.remote_as == router.asn %}
 neighbor {{ neighbor.ip }} update-source lo
 {% endif %}
{% endfor %}
 !
 address-family ipv4 unicast
{% for net in router.networks %}
  network {{ net }}
{% endfor %}
{% for neighbor in router.neighbors %}
  neighbor {{ neighbor.ip }} activate
{% endfor %}
 exit-address-family
!
end
```

### generate_configs.py

```python
from __future__ import annotations

import argparse
import ipaddress
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

BASE_DIR = Path(__file__).resolve().parent
INVENTORY_FILE = BASE_DIR / "routers.yaml"
TEMPLATES_DIR = BASE_DIR / "templates"
OUTPUT_DIR = BASE_DIR / "output"


def load_inventory(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)  # TOUJOURS safe_load()
    if not isinstance(data, dict) or "routers" not in data:
        raise ValueError("Format YAML invalide : clé racine 'routers' attendue.")
    return data["routers"]


def validate_routers(routers: list[dict]) -> None:
    seen_hostnames: set[str] = set()
    seen_loopbacks: set[str] = set()

    for r in routers:
        host = r["hostname"]
        if host in seen_hostnames:
            raise ValueError(f"Hostname dupliqué : {host}")
        seen_hostnames.add(host)

        lb = r["loopback_ip"]
        ipaddress.IPv4Address(lb)  # lève ValueError si IP invalide
        if lb in seen_loopbacks:
            raise ValueError(f"Loopback dupliquée ({lb}) sur {host}")
        seen_loopbacks.add(lb)

        asn = r["asn"]
        if not isinstance(asn, int) or isinstance(asn, bool) or not (1 <= asn <= 4294967295):
            raise ValueError(f"ASN invalide ({asn!r}) sur {host}")


def render_configs(routers: list[dict], target: str | None = None) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    env = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        trim_blocks=True,
        lstrip_blocks=True,
        undefined=StrictUndefined,  # échoue immédiatement si une variable manque !
    )
    template = env.get_template("bgp.j2")

    selected = [r for r in routers if target is None or r["hostname"] == target]
    if target and not selected:
        raise ValueError(f"Routeur '{target}' introuvable dans {INVENTORY_FILE.name}")

    for router in selected:
        rendered = template.render(router=router)
        out_file = OUTPUT_DIR / f"{router['hostname']}.cfg"
        out_file.write_text(rendered + "\n", encoding="utf-8")
        print(f"Généré : {out_file.relative_to(BASE_DIR)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Générateur de configs BGP via YAML + Jinja2")
    parser.add_argument("--router", help="Générer uniquement ce hostname (ex: R1)")
    args = parser.parse_args()

    try:
        routers = load_inventory(INVENTORY_FILE)
        validate_routers(routers)
        render_configs(routers, target=args.router)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(f"ERREUR de validation/génération : {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
