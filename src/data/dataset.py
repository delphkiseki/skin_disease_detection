from pathlib import Path

import albumentations as A
import cv2
import pandas as pd
import torch
from torch.utils.data import Dataset


class SkinLesionDataset(Dataset):
    """Dataset PyTorch pour la classification des lésions cutanées HAM10000."""

    def __init__(
        self,
        df: pd.DataFrame,
        images_dir: Path,
        transform: A.Compose | None = None,
        class_to_idx: dict[str, int] | None = None,
    ):
        self.df = df.reset_index(drop=True)
        self.images_dir = Path(images_dir)
        self.transform = transform

        if class_to_idx is None:
            classes = sorted(self.df["dx"].unique())
            self.class_to_idx = {classe: i for i, classe in enumerate(classes)}
        else:
            self.class_to_idx = class_to_idx

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        row = self.df.iloc[idx]
        image_id = str(row["image_id"])

        img_filename = image_id if image_id.endswith(".jpg") else f"{image_id}.jpg"
        img_path = self.images_dir / img_filename

        image = cv2.imread(str(img_path))
        if image is None:
            raise FileNotFoundError(f"Image introuvable ou illisible : {img_path}")
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        if self.transform:
            image = self.transform(image=image)["image"]
        else:
            image = torch.from_numpy(image).permute(2, 0, 1).float() / 255.0

        label_tensor = torch.tensor(self.class_to_idx[row["dx"]], dtype=torch.long)

        return image, label_tensor
