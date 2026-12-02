from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from src.utils.config import load_config


def prepare_datasets(config: dict) -> None:
    """Charge les métadonnées et effectue un split par lesion_id"""
    metadata_path = Path(config["paths"]["metadata_path"])
    processed_dir = Path(config["paths"]["processed_data_dir"])
    processed_dir.mkdir(parents=True, exist_ok=True)

    if not metadata_path.exists():
        raise FileNotFoundError(f"Le fichier {metadata_path} n'existe pas.")

    df = pd.read_csv(metadata_path)
    print(f"Nombre total d'images : {len(df)}")
    print(f"Nombre de lésions uniques : {df['lesion_id'].nunique()}")

    val_size = config["split"]["val_size"]
    test_size = config["split"]["test_size"]
    seed = config["project"]["seed"]

    # 1er split : Séparer le Test Set par lesion_id
    gss_test = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train_val_idx, test_idx = next(gss_test.split(df, groups=df["lesion_id"]))

    train_val_df = df.iloc[train_val_idx].copy()
    test_df = df.iloc[test_idx].copy()

    # 2ème split : Séparer Train Set et Validation Set par lesion_id
    relative_val_size = val_size / (1.0 - test_size)
    gss_val = GroupShuffleSplit(n_splits=1, test_size=relative_val_size, random_state=seed)
    train_idx, val_idx = next(gss_val.split(train_val_df, groups=train_val_df["lesion_id"]))

    train_df = train_val_df.iloc[train_idx].copy()
    val_df = train_val_df.iloc[val_idx].copy()

    # Vérification de l'absence totale de chevauchement de lesion_id
    train_lesions = set(train_df["lesion_id"])
    val_lesions = set(val_df["lesion_id"])
    test_lesions = set(test_df["lesion_id"])

    assert train_lesions.isdisjoint(val_lesions), "Data Leakage entre Train et Val !"
    assert train_lesions.isdisjoint(test_lesions), "Data Leakage entre Train et Test !"
    assert val_lesions.isdisjoint(test_lesions), "Data Leakage entre Val et Test !"

    print("\nVérification MLOps : Aucun chevauchement de lésion détecté entre les splits !")
    print(f"Train set : {len(train_df)} images ({train_df['lesion_id'].nunique()} lésions)")
    print(f"Val set   : {len(val_df)} images ({val_df['lesion_id'].nunique()} lésions)")
    print(f"Test set  : {len(test_df)} images ({test_df['lesion_id'].nunique()} lésions)")

    # Exporter les splits sous forme de fichiers CSV nettoyés
    train_df.to_csv(processed_dir / "train.csv", index=False)
    val_df.to_csv(processed_dir / "val.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)
    print(f"\nFichiers CSV enregistrés dans : {processed_dir}")


if __name__ == "__main__":
    cfg = load_config()
    prepare_datasets(cfg)
