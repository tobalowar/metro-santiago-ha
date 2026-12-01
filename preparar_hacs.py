"""Set the GitHub repository metadata before the first HACS installation."""
import argparse
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repositorio", help="Propietario/repositorio de GitHub")
parser.add_argument("--mantenedor", help="Usuario GitHub si el propietario es una organización")
args = parser.parse_args()
if not re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", args.repositorio):
    parser.error("Indica el repositorio como propietario/nombre")
owner = args.mantenedor or args.repositorio.split("/")[0]
if not re.fullmatch(r"[a-zA-Z0-9-]+", owner):
    parser.error("Indica el usuario mantenedor sin @")
path = Path(__file__).resolve().parent / "custom_components/metro_santiago/manifest.json"
manifest = json.loads(path.read_text(encoding="utf-8"))
url = f"https://github.com/{args.repositorio}"
manifest.update(documentation=f"{url}#readme", issue_tracker=f"{url}/issues", codeowners=[f"@{owner}"])
path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Manifiesto preparado para {url}")
