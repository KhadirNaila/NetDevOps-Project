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