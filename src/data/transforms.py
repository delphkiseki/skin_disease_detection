import albumentations as A
from albumentations.pytorch import ToTensorV2


def get_transforms(config: dict, is_train: bool = True) -> A.Compose:
    """Génère la pipeline Albumentations à partir de la configuration."""
    img_size = config["dataset"]["image_size"]
    aug = config["augmentation"]

    steps = [A.Resize(height=img_size, width=img_size)]

    if is_train:
        steps += [
            A.HorizontalFlip(p=aug["horizontal_flip_p"]),
            A.VerticalFlip(p=aug["vertical_flip_p"]),
            A.RandomRotate90(p=aug["random_rotate_90_p"]),
        ]

    steps += [
        A.Normalize(mean=tuple(aug["mean"]), std=tuple(aug["std"])),
        ToTensorV2(),
    ]
    return A.Compose(steps)
