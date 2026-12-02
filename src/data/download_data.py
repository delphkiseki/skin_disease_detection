import urllib.request
from pathlib import Path

from src.utils.config import load_config

METADATA_URL = "https://dataverse.harvard.edu/api/access/datafile/3172582?format=original"
HEADERS = {"User-Agent": "Mozilla/5.0"}


def download_metadata(config: dict) -> None:
    """Télécharge HAM10000_metadata.csv s'il n'est pas déjà présent localement."""
    metadata_path = Path(config["paths"]["metadata_path"])
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    if metadata_path.exists():
        print(f"fichier {metadata_path} déjà existant")
        return

    print("Téléchargement des métadonnées HAM10000 depuis Harvard Dataverse")
    tmp_path = metadata_path.with_suffix(".csv.part")
    req = urllib.request.Request(METADATA_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        tmp_path.write_bytes(resp.read())

    tmp_path.rename(metadata_path)
    print(f"Fichier téléchargé sous : {metadata_path}")


if __name__ == "__main__":
    cfg = load_config()
    download_metadata(cfg)
