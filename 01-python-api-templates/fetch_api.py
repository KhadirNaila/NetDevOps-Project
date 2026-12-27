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
if __name__ =/ "__main__":
raise SystemExit(main())
