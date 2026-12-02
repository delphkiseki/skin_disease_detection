import os
from pathlib import Path

import boto3
from botocore.client import BaseClient
from botocore.config import Config
from botocore.exceptions import ClientError
from src.utils.config import load_config
from tqdm import tqdm

DEFAULT_ENDPOINT = "https://minio.lab.sspcloud.fr"


def get_s3_client() -> BaseClient:
    """
    Client S3 : utilise le profil AWS défini par AWS_PROFILE (hors datalab),
    sinon les variables d'environnement d'Onyxia (sur le datalab).
    """
    endpoint = os.environ.get("AWS_S3_ENDPOINT", DEFAULT_ENDPOINT)
    if not endpoint.startswith(("http://", "https://")):
        endpoint = f"https://{endpoint}"

    session = boto3.Session(profile_name=os.environ.get("AWS_PROFILE"))
    return session.client(
        "s3",
        endpoint_url=endpoint,
        region_name="us-east-1",
        config=Config(connect_timeout=10, read_timeout=60, retries={"max_attempts": 3}),
    )


def ensure_bucket_exists(s3_client: BaseClient, bucket_name: str) -> None:
    """Vérifie que le bucket existe et est accessible, sinon tente de le créer."""
    try:
        s3_client.head_bucket(Bucket=bucket_name)
        print(f"Le bucket S3 '{bucket_name}' existe déjà.")
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code in ("403", "AccessDenied"):
            raise PermissionError(
                f"Accès refusé au bucket '{bucket_name}' : il appartient peut-être "
                "à un autre utilisateur, ou vos identifiants ont expiré."
            ) from e
        if code not in ("404", "NoSuchBucket"):
            raise
        print(f"Création du bucket S3 '{bucket_name}'...")
        s3_client.create_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' créé avec succès !")


def list_existing_keys(s3_client: BaseClient, bucket_name: str, prefix: str) -> set[str]:
    """Liste les clés déjà présentes sous un préfixe."""
    paginator = s3_client.get_paginator("list_objects_v2")
    keys: set[str] = set()
    for page in paginator.paginate(Bucket=bucket_name, Prefix=prefix):
        for obj in page.get("Contents", []):
            keys.add(obj["Key"])
    return keys


def upload_directory_to_s3(
    s3_client: BaseClient,
    local_dir: Path,
    bucket_name: str,
    s3_prefix: str,
) -> None:
    """Envoie les fichiers d'un dossier local vers S3, en sautant ceux déjà présents."""
    local_dir = Path(local_dir)
    if not local_dir.exists():
        raise FileNotFoundError(f"Le dossier local {local_dir} n'existe pas.")

    prefix = s3_prefix.rstrip("/")
    existing = list_existing_keys(s3_client, bucket_name, prefix)

    files = [p for p in local_dir.rglob("*") if p.is_file()]
    sent = skipped = 0

    for file_path in tqdm(files, desc=f"Envoi vers {prefix}", unit="fichier"):
        s3_key = f"{prefix}/{file_path.relative_to(local_dir).as_posix()}"
        if s3_key in existing:
            skipped += 1
            continue
        s3_client.upload_file(str(file_path), bucket_name, s3_key)
        sent += 1

    print(f"{sent} envoyés, {skipped} déjà présents.")


if __name__ == "__main__":
    config = load_config()
    bucket = os.environ.get("S3_BUCKET", config["s3"]["bucket_name"])

    raw_path = Path(config["paths"]["raw_data_dir"])
    processed_path = Path(config["paths"]["processed_data_dir"])

    s3 = get_s3_client()
    ensure_bucket_exists(s3, bucket)

    print("\nSynchronisation des métadonnées et splits vers S3...")
    upload_directory_to_s3(s3, processed_path, bucket, config["s3"]["processed_prefix"])

    print("\nSynchronisation des images brutes vers S3...")
    upload_directory_to_s3(s3, raw_path, bucket, config["s3"]["raw_prefix"])
