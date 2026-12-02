import urllib.request
import zipfile
from pathlib import Path

from src.utils.config import load_config

URL_PART_1 = (
    "https://dataverse.harvard.edu/api/access/datafile/"
    ":persistentId?persistentId=doi:10.7910/DVN/DBW86T/XJZSQ6"
)
URL_PART_2 = (
    "https://dataverse.harvard.edu/api/access/datafile/"
    ":persistentId?persistentId=doi:10.7910/DVN/DBW86T/IZEF3O"
)
HEADERS = {"User-Agent": "Mozilla/5.0"}
EXPECTED_IMAGES = 10015


def _download(url: str, dest: Path) -> None:
    """Télécharge url vers dest par blocs, via un fichier temporaire .part."""
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers=HEADERS)
    downloaded = 0
    next_report = 100 << 20

    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
        while chunk := resp.read(1 << 20):
            f.write(chunk)
            downloaded += len(chunk)
            if downloaded >= next_report:
                print(f"  {downloaded >> 20} Mo téléchargés...")
                next_report += 100 << 20

    tmp.rename(dest)

    if not zipfile.is_zipfile(dest):
        dest.unlink()
        raise RuntimeError(f"{dest.name} n'est pas un zip valide")


def _extract_jpgs(zip_path: Path, target_dir: Path) -> None:
    """Extrait uniquement les JPG, à plat dans target_dir."""
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.namelist():
            if member.lower().endswith(".jpg"):
                (target_dir / Path(member).name).write_bytes(zf.read(member))


def download_and_extract_images(config: dict) -> None:
    """Télécharge et extrait les 10 015 images HAM10000 dans data/raw/."""
    raw_dir = Path(config["paths"]["raw_data_dir"])
    raw_dir.mkdir(parents=True, exist_ok=True)

    existing = len(list(raw_dir.glob("*.jpg")))
    if existing >= EXPECTED_IMAGES:
        print(f"{existing} images déjà présentes dans {raw_dir}.")
        return

    for name, url in [("part_1", URL_PART_1), ("part_2", URL_PART_2)]:
        done_marker = raw_dir / f".{name}.done"
        if done_marker.exists():
            print(f"{name} déjà extraite.")
            continue

        zip_path = raw_dir / f"images_{name}.zip"
        if not zip_path.exists():
            print(f"{name} : téléchargement...")
            _download(url, zip_path)
        print(f"{name} : extraction...")
        _extract_jpgs(zip_path, raw_dir)
        zip_path.unlink()
        done_marker.touch()

    total = len(list(raw_dir.glob("*.jpg")))
    print(f"Extraction terminée : {total} images")
    if total != EXPECTED_IMAGES:
        print(f"{EXPECTED_IMAGES} images attendues, {total} trouvées.")


if __name__ == "__main__":
    cfg = load_config()
    download_and_extract_images(cfg)
