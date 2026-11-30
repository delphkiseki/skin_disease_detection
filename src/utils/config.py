from pathlib import Path
from typing import Any

import yaml


def load_config(config_path: str = "configs/config.yaml") -> dict[str, Any]:
    """
    Charge le fichier de configuration YAML du projet.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Le fichier de configuration {config_path} n'existe pas.")
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config


if __name__ == "__main__":
    cfg = load_config()
    print(f"Configuration '{cfg['project']['name']}' chargée!")
